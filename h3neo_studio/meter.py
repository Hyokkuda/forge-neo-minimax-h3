"""Stage progress for the single active Forge job."""
import html
import re
import threading
import time

def duration(s):
    m,s=divmod(max(0,int(s)),60)
    return f'{m}:{s:02}'

class Meter:
    def __init__(self):
        self.lock=threading.Lock()
        self.start(0)
        self.stage='Ready'
        self.active=False

    def start(self,steps):
        with self.lock:
            self.active=True
            self.steps=int(steps)
            self.start_time=self.since=time.monotonic()
            self.stage='Preparing models' if steps else 'Writing prompt'
            self.message='Waiting for the first update'
            self.fraction=None
            self.tiles=0

    def mark(self,message):
        with self.lock:
            self.message=message
            stage=self.stage
            fraction=self.fraction
            block=re.search(r'completed block (\d+)/(\d+)',message)
            unit=int(block[1])/int(block[2]) if block else 0.
            step=re.search(r'(?:DiT pass |Pass )(\d+)',message)
            tile=re.search(r'Refine tile (\d+)/(\d+)',message)
            export=re.search(r'frame (\d+)/(\d+)',message)
            if tile:
                stage='Refining tiles'
                fraction=(int(tile[1])-1+unit)/int(tile[2])
            elif step and self.steps:
                stage='Sampling'
                fraction=(int(step[1])-1+unit)/self.steps
            elif export:
                stage='Exporting copy'
                fraction=int(export[1])/max(1,int(export[2]))
            else:
                for prefix,label in [('Latent upscale','Latent enlargement'),('Encoding original','Encoding keyframes'),
                        ('Loading H3','Loading refinement model'),('Decoding','VAE decoding'),
                        ('Encoding MP4','Encoding MP4'),('Finishing','Exporting copy')]:
                    if message.startswith(prefix):
                        stage,fraction=label,None
                        break
            if stage!=self.stage:
                self.since=time.monotonic()
            self.stage=stage
            self.fraction=None if fraction is None else min(1,max(0,fraction))

    def finish(self,success,cancelled=False):
        with self.lock:
            self.active=False
            self.end=time.monotonic()
            if cancelled:
                self.stage='Cancelled'
                self.fraction=None
                self.message='Ready for another render.'
                return
            self.stage='Completed' if success else 'Stopped'
            self.fraction=1 if success else 0
            self.message='See the result below.' if success else 'Check the status below.'

    def display(self):
        with self.lock:
            now=time.monotonic() if self.active else getattr(self,'end',self.start_time)
            f=self.fraction
            pct='' if f is None else f' · {f:.0%}'
            eta=''
            if self.active and f is not None and .02<=f<1 and now-self.since>=2:
                eta=' · Stage ETA ~'+duration((now-self.since)*(1-f)/f)
            val='' if self.active and f is None else f'value="{f or 0}"'
            return (f'<div class="h3meter" data-active="{int(self.active)}"><strong>{self.stage}{pct}</strong>'
                    f' · Elapsed {duration(now-self.start_time)}{eta}<progress max="1" {val}></progress>'
                    f'<small>{html.escape(self.message) if self.stage!="Ready" else "Progress appears here during generation."}</small></div>')

meter=Meter()
