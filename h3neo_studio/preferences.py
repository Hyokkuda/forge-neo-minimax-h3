"""Local hardware advice, fixed folder shortcuts and writer prompts."""
import os
import re
import sys
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile
from . import core, catalog, editor

from .storage import writer_folder
CONTEXT=writer_folder('writer-context',('.txt','.yaml','.yml'))
GIB=1024**3
# Conservative single-GPU estimates for FP16 and short requests, not minimums.
WRITERS=[
 ('Qwen2-VL 2B Instruct','Qwen/Qwen2-VL-2B-Instruct',8),
 ('Qwen2.5-VL 3B Instruct','Qwen/Qwen2.5-VL-3B-Instruct',12),
 ('Qwen2.5-VL 7B · Huihui uncensored','huihui-ai/Qwen2.5-VL-7B-Instruct-abliterated',22),
 ('Qwen3-VL 2B Instruct','Qwen/Qwen3-VL-2B-Instruct',8),
 ('Qwen3-VL 4B Instruct','Qwen/Qwen3-VL-4B-Instruct',14),
 ('Qwen3-VL 4B · Huihui uncensored','huihui-ai/Huihui-Qwen3-VL-4B-Instruct-abliterated',14),
 ('Qwen3-VL 8B Instruct','Qwen/Qwen3-VL-8B-Instruct',24),
 ('Qwen3.5 4B · Huihui uncensored','huihui-ai/Huihui-Qwen3.5-4B-abliterated',14),
 ('Qwen4 35B A3B Instruct','Qwen/Qwen4-35B-A3B',84),
 ('Qwen4 35B A3B · Heterodoxin uncensored','heterodoxin/qwen4-35b-a3b-uncensored-safetensors',84)]
BUDGET={'Vision writer · '+name:need for name,repo,need in WRITERS}

def specs():
    ram=gpu=0
    name='GPU unknown'
    try:
        import psutil
        ram=round(psutil.virtual_memory().total/GIB)
    except Exception:
        pass
    try:
        import torch
        from backend import memory_management
        device=memory_management.get_torch_device()
        if device.type=='cuda':
            prop=torch.cuda.get_device_properties(device)
            name=prop.name
            gpu=round(prop.total_memory/GIB)
    except Exception:
        pass
    return name,gpu,ram

def advice(show=False):
    from .downloads import FILES
    name,gpu,ram=specs()
    header=f'{name} · {gpu or "?"} GiB VRAM · {ram or "?"} GiB RAM'
    if gpu<16 or ram<48:
        base='H3 fit uncertain. Try INT8 checkpoint + INT4 encoder, 384 px, Memory saver on, upscaling off. Heavy offload or an out-of-memory error is possible.'
    else:
        base='Start with INT8 FL2VA or REF2VA + INT4 ConvRot, both VAEs and matching Turbo. Try 512 px with Memory saver on.'
    writer='4B' if gpu>=14 and ram>=16 else '2B' if gpu>=8 and ram>=12 else None
    tip=('Start with Qwen3-VL '+writer+' Instruct.' if writer else 'Use manual prompts until writer memory is confirmed.')
    options=[]
    for label,(idx,repo,file) in FILES.items():
        if not show:
            if idx==7 and (gpu<BUDGET[label] or ram<max(12,BUDGET[label]) or 'Qwen3-VL' not in label): continue
            if idx==2 and 'INT8' in label and (gpu<40 or ram<80): continue
            if idx==8 and (gpu<24 or ram<48): continue
        options.append(label)
    return header+'\n'+base+'\n'+tip+' Estimates use total memory. Close other GPU apps. Show all includes experimental models.',options

def context_path(mode):
    if mode not in core.MODES: raise ValueError('Unknown H3 mode')
    return CONTEXT/(mode+'.txt')

def vision_instructions(mode):
    return editor.instructions(mode)+"""
The user's direction sets the action. Use the actual frames for visual continuity. Lead with visible style, framing and subjects, then movement in sequence. Give each action a cause, physical follow-through and a settled end pose. Match the requested pacing to the supplied duration. Keep hands, props and eye lines consistent. Preserve any stationary camera or still pose explicitly requested. For matching endpoints, describe a motion that returns naturally. Use camera movement for changes in distance unless a cut is requested.
Only speakers receive IDs. Describe each speaker's voice briefly at first appearance. Keep delivery, identity and gestures outside <d>. For off-screen voiceover keep the visible character's lips closed. Copy dialogue exactly unless the user requests translation. Include environmental reactions and concrete sounds. Output only the required fields. Forge adds alignment and duration."""

def read(mode):
    try:
        return context_path(mode).read_text(encoding='utf-8').strip() or vision_instructions(mode)
    except FileNotFoundError:
        return vision_instructions(mode)

def save(mode,text):
    target=context_path(mode)
    if not text.strip() or len(text)>100000:
        return 'Use 1–100,000 characters.'
    CONTEXT.mkdir(parents=True,exist_ok=True)
    with NamedTemporaryFile(mode='w',encoding='utf8',dir=CONTEXT,delete=False) as tmp:
        tmp.write(text.strip())
    os.replace(tmp.name,target)
    return 'Saved '+mode+' instructions. The next draft uses them.'

def browse(i,selected=None):
    from modules import shared
    opts=getattr(shared,'cmd_opts',None)
    if opts is None or any(getattr(opts,k,False) for k in ('hide_ui_dir_config','listen','share','server_name','ngrok')):
        return 'Opening folders is disabled for shared or restricted sessions.'
    try:
        path=CONTEXT if i==9 else Path(catalog.location(i,selected,strict=True))
        path.mkdir(parents=True,exist_ok=True)
        if sys.platform=='win32': os.startfile(str(path))
        else: subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(path)])
        return 'Opened on the Forge computer · '+str(path)
    except (OSError,ValueError) as exc:
        return str(exc)

def discover():
    try:
        import requests
        found={}
        for params in [dict(author='Qwen',search='Qwen'),dict(search='qwen',filter='abliterated'),dict(search='qwen',filter='uncensored')]:
            response=requests.get('https://huggingface.co/api/models',params=dict(params, pipeline_tag='image-text-to-text',sort='createdAt',direction=-1,limit=50),timeout=12)
            response.raise_for_status()
            for item in response.json():
                repo=item.get('id','')
                m=re.search(r'qwen[-_ ]?(\d{1,2})(?:\.(\d+))?(?!\d)',repo.split('/')[-1],re.I)
                if not m or not re.fullmatch(r'[\w.-]+/[\w.-]+',repo) or re.search('gguf|mlx|gptq|awq|fp8|adapter',repo,re.I): continue
                if item.get('library_name') not in (None,'transformers'): continue
                found[repo]=(int(m[1]),int(m[2] or 0))
        rows=sorted(found,key=found.get,reverse=True)[:20]
        return 'Unverified vision candidates · check model cards and Transformers support before manual installation.\n'+'\n'.join(catalog.HF+r for r in rows) if rows else 'No matching vision models returned.'
    except Exception as e:
        return 'Hub check failed · '+str(e)[:250]

def import_character(mode):
    """Read a local TextGen character without importing its chat wrapper or greeting."""
    import gradio as gr
    try:
        import yaml
        path=CONTEXT/'assistant.yaml'
        if path.stat().st_size>512000:
            raise ValueError('Use a character file smaller than 512 KB.')
        data=yaml.safe_load(path.read_text(encoding='utf-8-sig'))
        text=data['context'].strip()
        if not text:
            raise ValueError('The character has no context.')
        if 'RULES FOR ALL MODES' in text and 'REPLY FORMAT' in text:
            text=text[text.index('RULES FOR ALL MODES'):]
        text=text.replace('{{char}}','the H3 prompt writer').replace('{{user}}','the user')
        text=vision_instructions(mode)+'\n\nAdditional scene guidance follows.\n'+text+(
            '\n\nForge output contract takes precedence over any chat or alignment instructions above. '
            'Use the supplied images and the selected '+mode+' mode.\n'+editor.instructions(mode))
        if len(text)>100000:
            raise ValueError('Imported prompt exceeds 100,000 characters.')
        return text,f'Loaded {len(text):,} characters. Review before saving. Long prompts may need 32K or more context tokens.'
    except FileNotFoundError:
        return gr.update(),'Put your TextGen character file in the instructions folder as assistant.yaml.'
    except Exception as exc:
        return gr.update(),'Could not import context • '+str(exc)
