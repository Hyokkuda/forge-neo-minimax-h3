"""Silent per-job motion previews. No sampler replacement, sockets or uploads."""
import base64
import io
import os
import threading
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image

_lock=threading.Lock()
_current=None
TINY='Tiny H3 · CPU'
OPTIONS=[
 ('interval',1,'Update every N sampling passes',1,8),
 ('frames',12,'Maximum frames per loop (1 for a still)',1,48),
 ('fps',6,'Preview playback FPS only',1,24),
 ('size',512,'Preview longest side in pixels (Tiny detail up to 512)',128,768),
 ('quality',88,'Preview WebP quality',30,95)]


def decoders(models):
    root=Path(models)
    return {p.relative_to(root).as_posix():p for directory in ('VAE-taesd','vae_approx','VAE-approx')
            for p in (root/directory).rglob('*.safetensors') if p.is_file() and p.stat().st_size<256*1024**2}


def settings(shared,gr,section):
    from modules import paths_internal
    def add(key,default,label,*args):
        shared.opts.add_option('h3_motion_'+key,shared.OptionInfo(default,'Live preview · '+label,*args,section=section))
    add('decoder','Fast RGB','decoder (Tiny requires models/VAE-taesd/taeh3.safetensors, otherwise RGB)',
        gr.Radio,dict(choices=['Fast RGB',TINY]))
    add('weights','Auto','tiny model · H3 only (restart Forge to rescan)',gr.Dropdown,
        dict(choices=['Auto',*sorted(decoders(paths_internal.models_path))]))
    for key,default,label,lo,hi in OPTIONS:
        add(key,default,label,gr.Slider,dict(minimum=lo,maximum=hi,step=1))
    add('file',False,'write latest.webp for local bots in the video folder under h3-preview (shared across jobs)')


def encode(frames,size,fps,quality):
    pics=[]
    for frame in frames:
        pic=Image.fromarray(frame)
        scale=size/max(pic.size)
        pics.append(pic.resize(tuple(max(1,round(x*scale)) for x in pic.size),Image.Resampling.LANCZOS))
    buf=io.BytesIO()
    pics[0].save(buf,format='WEBP',save_all=True,append_images=pics[1:],duration=round(1000/fps),
                 loop=0,quality=quality,method=2)
    return buf.getvalue()


def rgb(samples,factors,bias):
    pixels=np.moveaxis(samples,1,-1) @ np.asarray(factors,np.float32)+np.asarray(bias,np.float32)
    return np.clip((pixels+1)*127.5,0,255).astype(np.uint8)


def is_temporal(state):
    # Layer 2 is ReLU in both layouts. Video uses temporal grow convolutions.
    return '7.conv.weight' in state and '13.conv.weight' in state


def tiny(samples,path,cache,size=512):
    import torch
    from safetensors.torch import load_file
    from forge_h3.native import taeh3
    with torch.inference_mode():
        if not cache:
            state=load_file(str(path),device='cpu')
            for prefix in ('decoder.','taesd_decoder.'):
                if prefix+'1.weight' in state:
                    state={k[len(prefix):]:v for k,v in state.items() if k.startswith(prefix)}
                    break
            temporal=is_temporal(state)
            if state['1.weight'].shape[1]!=24:
                raise ValueError('Expected an H3 decoder with 24 input channels')
            # Meta initialization avoids consuming the renderer's random sequence.
            with torch.device('meta'):
                model=taeh3.video_decoder() if temporal else taeh3.decoder()
            model.load_state_dict(state,assign=True)
            cache.extend([model.float().eval(),temporal])
        model,temporal=cache
        x=torch.from_numpy(samples)
        h,w=x.shape[-2:]
        scale=min(1.,min(32,max(8,round(size/16)))/max(h,w))
        x=torch.nn.functional.interpolate(x,size=(max(1,round(h*scale)),max(1,round(w*scale))),mode='area')
        if temporal:
            # The H3 decoder needs 5k+2 tokens. Bound CPU activation memory.
            if len(x)==1:
                return taeh3.decode_middle(model,x.unsqueeze(2)).mul(255).byte().permute(0,2,3,1).numpy()
            count=min(12,2+5*((len(x)-2)//5))
            x=x[np.linspace(0,len(x)-1,count,dtype=int)]
            y=taeh3.decode_video(model,x.movedim(0,1).unsqueeze(0))[0]
            y=y[np.linspace(0,len(y)-1,min(len(samples),len(y)),dtype=int)]
        else:
            y=torch.cat([model(batch) for batch in x.split(2)])
        return y.clamp(0,1).mul(255).byte().permute(0,2,3,1).numpy()


def poll(ticket,seen):
    from .meter import meter
    import gradio as gr
    with _lock:
        job=_current
        if not ticket or not job or job.ticket!=ticket:
            return meter.display(),'',None
        if seen==job.version:
            return meter.display(),gr.update(),seen
        return meter.display(),job.html,job.version


class Motion:
    def __init__(self,ticket,opts,folder,models):
        global _current
        self.ticket=ticket
        self.busy=threading.Lock()
        self.cache=[]
        self.version=0
        self.html='Waiting for the first sampling pass…'
        self.path=Path(models)/'VAE-taesd'/'taeh3.safetensors'
        self.use_tiny=getattr(opts,'h3_motion_decoder','')==TINY
        if self.use_tiny:
            choices=decoders(models)
            selection=getattr(opts,'h3_motion_weights','Auto')
            if selection!='Auto':
                self.path=choices.get(selection)
            elif not self.path.exists():
                self.path=next((p for p in choices.values() if 'h3' in p.stem.lower() or 'tae3' in p.stem.lower()),None)
        for key,default,label,lo,hi in OPTIONS:
            setattr(self,key,max(lo,min(hi,int(getattr(opts,'h3_motion_'+key,default)))))
        self.file=Path(folder)/'h3-preview'/'latest.webp' if getattr(opts,'h3_motion_file',False) else None
        self.failed=False
        with _lock:
            _current=self
        print(f'[H3 preview] {TINY if self.use_tiny else "Fast RGB"} • {self.size}px • {self.frames} frames')

    def close(self):
        global _current
        with _lock:
            if _current is self:
                _current=None
                if self.file:
                    try: self.file.unlink(missing_ok=True)
                    except OSError as exc: print('[H3 preview] cleanup:',exc)

    def error(self,exc):
        self.failed=True
        print('[H3 preview] disabled for this job:',exc)
        with _lock:
            self.html='Preview unavailable. Rendering continues.'
            self.version+=1

    def capture(self,x,v,timestep,step):
        if self.failed or (step!=1 and step%self.interval) or not self.busy.acquire(False):
            return
        try:
            # H3 flow returns velocity. Only copy selected video slices to CPU.
            n=x.shape[2]
            idx=[n//2] if self.frames==1 else np.linspace(0,n-1,min(n,self.frames)).round().astype(int)
            def sample(t):
                return np.stack([t[0,:,int(i)].detach().cpu().float().numpy() for i in idx])
            samples=sample(x)-float(timestep.flatten()[0])/1000*sample(v)
            threading.Thread(target=self.work,args=(samples,step),daemon=True,name='H3 motion preview').start()
        except Exception as exc:
            self.busy.release()
            self.error(exc)

    def work(self,samples,step):
        try:
            frames=None
            mode='Fast RGB'
            if self.use_tiny:
                try:
                    if not self.path: raise ValueError('No local H3 tiny decoder found')
                    frames=tiny(samples,self.path,self.cache,self.size)
                    mode='Tiny H3'
                except Exception as exc:
                    print('[H3 preview] Tiny unavailable, using RGB:',exc)
                    self.use_tiny=False
                    self.cache.clear()
                    self.fallback=True
            if frames is None:
                from forge_h3.native.model import MiniMaxH3Latent
                fmt=MiniMaxH3Latent()
                frames=rgb(samples,fmt.latent_rgb_factors,fmt.latent_rgb_factors_bias)
                if getattr(self,'fallback',False): mode+=' (Tiny unavailable)'
            self.publish(encode(frames,self.size,self.fps,self.quality),step,mode)
        except Exception as exc:
            self.error(exc)
        finally:
            self.busy.release()

    def publish(self,data,step,mode):
        src=base64.b64encode(data).decode('ascii')
        with _lock:
            if _current is not self: return
            self.version+=1
            self.html=(f'<div class="h3-motion">Pass {step} · {mode} · approximate motion only'
                       f'<img alt="Intermediate video preview" src="data:image/webp;base64,{src}"></div>')
            if self.file:
                tmp=None
                try:
                    self.file.parent.mkdir(parents=True,exist_ok=True)
                    with tempfile.NamedTemporaryFile(dir=self.file.parent,delete=False) as f:
                        tmp=f.name
                        f.write(data)
                    os.replace(tmp,self.file)
                except OSError as exc:
                    print('[H3 preview] file update skipped:',exc)
                    if tmp: Path(tmp).unlink(missing_ok=True)
