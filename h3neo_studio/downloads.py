"""Public Hugging Face downloads for a fixed model catalog. No remote code."""
import hashlib
import json
import re
import shutil
import threading
import urllib.request
from pathlib import Path
from . import catalog

LABELS=['Checkpoint · FL2VA INT8','Checkpoint · REF2VA INT8','Text encoder · INT8 ConvRot',
        'Video VAE · FP16','Audio VAE · FP32','Frame LoRA · Turbo 8 steps','Reference LoRA · Turbo 4 steps']
FILES={label:(i,*catalog.LINKS[i][len(catalog.HF):].split('/blob/main/')) for i,label in enumerate(LABELS)}
FILES['Text encoder · INT4 ConvRot (Abiray)']=(2,'Abiray/MiniMax-H3-GGUF','text_encoders/qwen3vl_32b_minimax_h3_int4_convrot.safetensors')
FILES['Latent upscaler · 3D BF16']=(8,'LBH-123-AI/Minimax_h3_latent_Upscaler','minimax_h3_latent_upscaler_3d_conv_v1/minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors')
from .preferences import WRITERS,BUDGET
for name,repo,need in WRITERS:
    FILES['Vision writer · '+name]=(7,repo,None)

def destination(label):
    idx,repo,file=FILES[label]
    return Path(catalog.location(idx))/(Path(file).name if file else repo.split('/')[-1])

def describe(label):
    if label not in FILES:
        return 'Choose a model to see its destination.'
    _,repo,file=FILES[label]
    note=f'\nEstimated VRAM budget {BUDGET[label]} GiB · full FP16 · Requires compatible Transformers. Community names reflect publisher claims.' if label in BUDGET else ''
    return f'{repo} → {destination(label)}'+note

def manifest(repo,file):
    from huggingface_hub import HfApi
    data=HfApi(token=False).model_info(repo,files_metadata=True,timeout=30)
    if not re.fullmatch('[0-9a-f]{40}',data.sha):
        raise ValueError('Invalid Hub revision')
    items=[]
    for entry in data.siblings:
        name=entry.rfilename
        if file:
            if name!=file: continue
        elif not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*\.(json|jinja|txt|model|safetensors)',name):
            continue
        lfs=entry.lfs
        digest=(getattr(lfs,'sha256',None) or (lfs.get('sha256') if isinstance(lfs,dict) else None)) if lfs else None
        if not entry.size or (name.endswith('.safetensors') and not digest):
            raise ValueError('Missing size or SHA256 for '+name)
        items.append((name,entry.size,digest or entry.blob_id))
    names={v[0] for v in items}
    if not any(n.endswith('.safetensors') for n in names) or (not file and 'config.json' not in names):
        raise ValueError('Incomplete model listing. Check the model source.')
    return data.sha,items

def check_stop():
    if stop.is_set():
        raise InterruptedError('Stopped. Select the same download to resume.')

def transfer(url,part,size,digest,notify):
    offset=part.stat().st_size if part.exists() else 0
    if offset>size:
        raise ValueError('Oversized partial file: '+str(part))
    if offset<size:
        headers={'Range':f'bytes={offset}-'} if offset else {}
        req=urllib.request.Request(url,headers=headers)
        with urllib.request.urlopen(req,timeout=60) as response:
            if response.status==200:
                offset=0
            elif response.status!=206 or not response.headers.get('Content-Range','').startswith(f'bytes {offset}-'):
                raise ValueError('Invalid download range')
            with part.open('ab' if offset else 'wb') as f:
                while offset<size:
                    check_stop()
                    block=response.read(min(size-offset,4*1024**2))
                    if not block:
                        raise IOError('Transfer interrupted. Start again to resume.')
                    f.write(block)
                    offset+=len(block)
                    notify(offset,False)
    notify(size,True)
    if not digest:
        raise ValueError('Missing content hash')
    h=hashlib.sha256() if len(digest)==64 else hashlib.sha1(f'blob {size}\0'.encode())
    with part.open('rb') as f:
        for block in iter(lambda:f.read(4194304),b''):
            check_stop()
            h.update(block)
    if h.hexdigest()!=digest:
        part.unlink()
        raise ValueError('Content hash mismatch. Discarded the partial file. Retry the download.')

def install(label,notify):
    _,repo,file=FILES[label]
    dest=destination(label)
    if dest.exists():
        raise FileExistsError(f'Already exists. Left unchanged: {dest}')
    rev,items=manifest(repo,file)
    dest.parent.mkdir(parents=True,exist_ok=True)
    stage=dest.parent/('.h3-'+hashlib.sha256((repo+rev+str(file)).encode()).hexdigest()[:24]+'.partial')
    if stage.is_symlink(): raise ValueError('Invalid staging location')
    stage.mkdir(exist_ok=True)
    total=sum(s for _,s,_ in items)
    if shutil.disk_usage(stage).free < total-sum(p.stat().st_size for p in stage.glob('*.part'))+128*1024**2:
        raise IOError('Insufficient disk space. Full download is %.2f GB.'%(total/1e9))
    done=0
    for name,size,digest in items:
        check_stop()
        part=stage/(Path(name).name+'.part')
        if part.is_symlink(): raise ValueError('Invalid partial file')
        def progress(n,checking):
            notify(f'{"Verifying" if checking else "Downloading"} {Path(name).name} · {(done+n)/total:.1%} · {(done+n)/1e9:.2f}/{total/1e9:.2f} GB')
        progress(0,False)
        transfer(f'{catalog.HF}{repo}/resolve/{rev}/{name}',part,size,digest,progress)
        done+=size
    check_stop()
    if dest.exists(): raise FileExistsError(str(dest))
    if file:
        part.rename(dest)
        stage.rmdir()
    else:
        for name,_,_ in items:
            (stage/(name+'.part')).rename(stage/name)
        stage.rename(dest)
    notify(f'Installed · {dest}\nRefresh model lists, select the model and click Remember models.')

lock=threading.Lock()
stop=threading.Event()
message='No download running.'

def update(value):
    global message
    message=value

def start(label):
    if label not in FILES: return 'Choose a model first.'
    if not lock.acquire(False): return status()
    stop.clear()
    update('Checking model files on Hugging Face…')
    def run():
        try:
            install(label,update)
        except Exception as exc:
            update('Download · '+str(exc).split('?')[0][:500])
        finally:
            lock.release()
    threading.Thread(target=run,daemon=True,name='H3 model download').start()
    return status()

def cancel():
    if lock.locked():
        stop.set()
        return 'Stopping after the current network operation…'
    return status()

def status():
    return ('↓ ' if lock.locked() else '')+message
