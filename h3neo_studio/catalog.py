import re
from pathlib import Path

HF='https://huggingface.co/'
H3=HF+'Comfy-Org/MiniMax-H3/blob/main/'
PATHS=['Stable-diffusion/MMH3','Stable-diffusion/MMH3','text_encoder/MMH3','VAE/MMH3','VAE/MMH3',
       'Lora/MMH3','Lora/MMH3','MiniMax-H3/writer','latent_upscale_models/MMH3']
LINKS=[H3+x+'.safetensors' for x in (
'diffusion_models/minimax_h3_fl2va_pruned_int8_convrot','diffusion_models/minimax_h3_ref2va_pruned_int8_convrot',
'text_encoders/qwen3vl_32b_minimax_h3_int8_convrot','vae/minimax_h3_video_vae_fp16','vae/minimax_h3_audio_vae_fp32',
'loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16','loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16')]
LINKS.extend([HF+'Qwen/Qwen3-VL-4B-Instruct/tree/main',HF+'LBH-123-AI/Minimax_h3_latent_Upscaler/tree/main/minimax_h3_latent_upscaler_3d_conv_v1'])

def family(name):
    text=str(name).casefold()
    compact=re.sub('[^a-z0-9]','',text)
    return any(tag in compact for tag in ('mmh3','minimaxh3','fl2v','ref2v')) or bool(re.search(r'(?<![a-z0-9])h3(?![a-z0-9])',text))


def registered(i):
    """Only trust paths enumerated on the server, never a browser-supplied path."""
    if i in (0,1):
        from modules import sd_models
        entries=sd_models.checkpoints_list
    elif i in (2,3,4):
        from modules_forge import main_entry
        return {str(k):Path(v) for k,v in main_entry.module_list.items() if v}
    elif i in (5,6):
        import networks
        entries=networks.available_networks
    elif i==8:
        from . import latent
        return latent.catalog()
    else:
        return {}
    return {str(k):Path(v.filename) for k,v in list(entries.items()) if getattr(v,'filename',None)}


def children(folder):
    try:
        return sorted(folder.iterdir(),key=lambda p:p.name.casefold())
    except OSError:
        return []


def writers(root):
    folders=[root/'MiniMax-H3'/'writer']
    folders.extend(p/'writer' for p in children(root) if family(p.name) and p.is_dir())
    result={}
    for folder in dict.fromkeys(folders):
        for p in children(folder):
            if not p.name.startswith('.') and (p/'config.json').is_file():
                result.setdefault(p.name,p)
    from .gguf_writer import discover
    result.update(discover(folders))
    return result


def location(i,selected=None,*,strict=False):
    from modules import paths_internal
    root=Path(paths_internal.models_path)
    default=root/PATHS[i]
    chosen=selected not in (None,'','(off)')
    if i==7:
        available=writers(root)
        if chosen and selected in available:
            return str(available[selected].parent if available[selected].is_file() else available[selected])
        if chosen and strict:
            raise ValueError('Writer unavailable. Refresh model lists.')
        if available:
            return str(next(iter(available.values())).parent)
        return str(next((d/'writer' for d in children(root) if family(d.name) and (d/'writer').is_dir()),default))

    base=default.parent
    try:
        paths=registered(i)
    except (ImportError,AttributeError,OSError):
        paths={}
    if chosen:
        file=paths.get(selected)
        if file is None and i in (5,6) and not paths:
            file=next((f for f in base.rglob('*.safetensors') if f.stem==selected),None)
        if file is not None and file.is_file():
            return str(file.absolute().parent)
        if strict:
            raise ValueError('Selected file unavailable. Refresh model lists and select it again.')

    # Populated locations take precedence over empty legacy folders.
    folders=[]
    loose=False
    for entry in children(base):
        if i!=8 and not matches(i,entry.name,entry.relative_to(root)):
            continue
        if i==8 and not family(entry.name):
            continue
        if entry.is_dir():
            folders.append(entry)
        elif entry.suffix.lower() in ('.safetensors','.ckpt','.pt','.gguf'):
            loose=True
    for folder in folders:
        if any(f.suffix.lower() in ('.safetensors','.ckpt','.pt','.gguf') and f.is_file() for f in children(folder)):
            return str(folder)
    if loose:
        return str(base)
    for name,path in paths.items():
        if (matches(i,name,path) if i!=8 else family(path)) and path.is_file():
            return str(path.absolute().parent)
    return str(folders[0] if folders else default)

def matches(i,name,path=''):
    if i>=7: return True
    s=(name+' '+str(path)).lower().replace('\\','/')
    compact=re.sub('[^a-z0-9]','',s)
    ref='ref2v' in compact
    frame='fl2v' in compact
    if not family(s):
        return False
    if i in (0,5): return not ref or frame
    if i in (1,6): return not frame or ref
    if i==2: return not ('vae' in s or 'upscal' in s or 'audio' in s or 'video' in s)
    if i==3: return 'audio' not in s and ('vae' in s or 'video' in s)
    return 'audio' in s or ('vae' in s and 'video' not in s)

def filtered(lists,paths,saved,show_all=False):
    if show_all: return lists
    from .storage import resolve_name
    result=[]
    for i,group in enumerate(lists):
        selected=resolve_name(saved[i],group)
        result.append([x for x in group if x==selected or matches(i,x,paths.get((i,x),''))])
    return result
