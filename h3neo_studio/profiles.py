"""Local draft sampling preferences keyed by the selected writer."""
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
from . import core

from .storage import writer_folder
STORE=writer_folder('writer-presets',('.json',))
FIELDS={
 'temperature':('Temperature · 0 for greedy',0,2,.05),
 'top_p':('Top P',.01,1,.01),'top_k':('Top K · 0 disables',0,200,1),
 'min_p':('Min P',0,1,.01),'repetition_penalty':('Repetition penalty',.5,2,.01),
 'tokens':('Max new tokens',512,8192,128),'image':('Image long edge',256,1536,64),
 'seed':('Draft seed · −1 random',-1,2147483647,1),
 'context':('GGUF context tokens',4096,131072,1024),
 'layers':('GPU layers · −1 auto fit',-1,160,1),
 'dry_multiplier':('DRY multiplier',0,3,.05),'dry_base':('DRY base',1,3,.05),
 'dry_allowed_length':('DRY allowed length',1,64,1),
 'dry_penalty_last_n':('DRY history',0,131072,1024)}
KEYS=[*FIELDS,'cpu_projector']
def defaults(name):
    name=(name or '').lower()
    gg=name.startswith('gguf')
    large='qwen4' in name or 'qwen3.8' in name
    return dict(temperature=.7 if gg else 0.,top_p=.8 if gg else .9,top_k=20 if gg else 40,
                min_p=0.,repetition_penalty=1.,tokens=4096 if large else 1536,
                image=768 if large or '4b' in name else 640,seed=-1,
                context=16384 if large else 8192,layers=-1,dry_multiplier=.8 if gg else 0.,
                dry_base=1.75,dry_allowed_length=16,dry_penalty_last_n=16384,
                cpu_projector='35b' in name or '27b' in name)
def path(name):
    return STORE/(hashlib.sha256((name or '').encode()).hexdigest()+'.json')
def validate(values):
    out={}
    for k,(_,lo,hi,step) in FIELDS.items():
        x=float(values[k])
        if not math.isfinite(x) or not lo<=x<=hi:
            raise ValueError('Invalid '+k)
        out[k]=int(x) if step>=1 else x
    out['cpu_projector']=bool(values['cpu_projector'])
    if out['tokens']>=out['context']:
        raise ValueError('Leave room in the context for images and instructions.')
    return out
def get(name):
    data=defaults(name)
    if name and path(name).is_file():
        data.update(json.loads(path(name).read_text(encoding='utf8')))
    return validate(data)
def save(name,*values):
    if not name or name==core.OFF:
        return 'Select a vision writer first.'
    try:
        data=validate(dict(zip(KEYS,values)))
        STORE.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w',dir=STORE,delete=False) as out:
            json.dump(data,out,indent=2)
        os.replace(out.name,path(name))
        return 'Saved for '+name
    except Exception as exc:
        return str(exc)
def panel(gr,model,initial=None):
    try:
        preset=get(initial)
    except (OSError,ValueError):
        preset=defaults(initial)
    with gr.Accordion('Writer sampling • per model',open=False):
        gr.Markdown('Select the vision writer above, then save changes here before drafting. Temperature 0 uses greedy decoding. GGUF defaults use the TextGen DRY example. The context and GPU controls below apply to llama.cpp only.')
        controls=[]
        for i,k in enumerate(FIELDS):
            if k=='context':
                gr.Markdown('**GGUF only** · Auto fit leaves a 2 GiB target margin. Larger contexts use more memory.')
            label,lo,hi,delta=FIELDS[k]
            controls.append(gr.Slider(lo,hi,step=delta,value=preset[k],label=label))
        controls.append(gr.Checkbox(label='Run GGUF vision projector on CPU to reduce VRAM',value=preset['cpu_projector']))
        for control in controls:
            control.do_not_save_to_config=True
        with gr.Row():
            commit=gr.Button('Save writer preset',size='sm')
            reload=gr.Button('Load saved',size='sm')
            reset=gr.Button('Show defaults',size='sm')
        status=gr.Textbox(label='Writer preset',interactive=False)
        def load(name):
            settings=get(name)
            return [settings[k] for k in KEYS]+['Active preset • '+str(name)]
        def clear(name):
            settings=defaults(name)
            return [settings[k] for k in KEYS]+['Suggested defaults • save to apply']
        model.change(load,[model],controls+[status],queue=False)
        reload.click(load,[model],controls+[status],queue=False)
        reset.click(clear,[model],controls+[status],queue=False)
        commit.click(save,[model]+controls,[status],queue=False)
