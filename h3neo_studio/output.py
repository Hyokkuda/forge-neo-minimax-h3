"""Forge video destination and optional, non-destructive FFmpeg finishing."""
import json
from pathlib import Path
import subprocess
import tempfile


def folder(opts, root):
    configured = getattr(opts,'outdir_samples','') or getattr(opts,'outdir_videos','')
    return (Path(configured).expanduser() if configured else Path(root or '.')/'outputs'/'videos').resolve()


def finish(source, count, smooth, sharpen, crf, executable, cancelled, mark):
    source=Path(source)
    filters=[]
    suffix=''
    frames=count
    if smooth:
        frames=2*count-1
        suffix+='-48fps'
        filters.extend(['tpad=stop_mode=clone:stop=3',
                        'minterpolate=fps=48:mi_mode=mci:me_mode=bilat:me=epzs:mb_size=16:search_param=16',
                        f'trim=end_frame={frames}'])
    if sharpen:
        suffix+='-sharp'
        filters.append('unsharp=5:5:0.45:3:3:0')
    if not filters:
        return str(source)
    target=source.with_name(source.stem+suffix+'.mp4')
    with tempfile.TemporaryDirectory(dir=source.parent,prefix='.h3-finish-') as temp:
        video=Path(temp)/'copy.mp4'
        cmd=[executable,'-nostdin','-v','error','-i',str(source),'-map','0:v:0','-map','0:a?',
             '-vf',','.join(filters),'-c:v','libx264','-preset','fast','-crf',str(int(crf)),
             '-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','-progress','pipe:1',str(video)]
        mark('Finishing copy | original saved')
        with tempfile.TemporaryFile() as log, subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=log,
                text=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as proc:
            try:
                for line in proc.stdout:
                    if cancelled():
                        raise InterruptedError('Finishing stopped')
                    if line.startswith('frame='):
                        mark(f"Finishing copy | frame {line.split('=')[1].strip()}/{frames}")
                if proc.wait():
                    log.seek(0)
                    raise RuntimeError(log.read().decode(errors='replace')[-500:])
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        if cancelled():
            raise InterruptedError('Finishing stopped')
        video.replace(target)
    meta=source.with_suffix('.json')
    data=json.loads(meta.read_text(encoding='utf-8')) if meta.exists() else {}
    data.update(source_video=source.name,frames=frames,fps=48 if smooth else 24,
                interpolation='FFmpeg minterpolate' if smooth else None,sharpen=sharpen)
    target.with_suffix('.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    return str(target)
