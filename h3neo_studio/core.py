from PIL import Image, ImageOps
from forge_h3.contracts import FPS, MIN_FRAMES, MAX_FRAMES, FRAME_STEP
MODES = ['T2VA','I2VA','FL2VA','L2VA','REF2VA']
SLOTS = ['Opening frame','Closing frame','Reference images','Reference videos','Reference audio']
VISIBLE = [(),(0,),(0,1),(1,),(2,3,4)]
def media(mode, inputs):
    result=[]
    for i in VISIBLE[MODES.index(mode)]:
        values=inputs[i] or []
        if not isinstance(values,list):
            values=[values]
        if i<2 and not values:
            raise ValueError('Add the '+SLOTS[i].lower()+'.')
        if len(values)>[1,1,9,3,3][i]:
            raise ValueError('Too many files in '+SLOTS[i])
        for j,file in enumerate(values):
            result.append((['image','image','image','video','audio'][i], i if i<2 else j, file))
    if mode=='REF2VA' and not 1<=len(result)<=12:
        raise ValueError('Choose 1 to 12 reference files in total.')
    return result


def dimensions(aspect,short,files):
    ratio=4/3
    if aspect!='Auto':
        a,b=map(int,aspect.split(':'))
        ratio=a/b
    elif files and files[0][0]=='image':
        w,h=picture(files[0][2]).size
        ratio=max(.4,min(2.5,w/h))
    short=int(short)
    long=32*round(short*max(ratio,1/ratio)/32)
    return (long,short) if ratio>=1 else (short,long)


OFF='(off)'
LABELS=['FL2VA checkpoint','REF2VA checkpoint','Qwen3-VL H3 text encoder','H3 video VAE','H3 audio VAE',
        'Frame modes • LoRA','REF2VA • LoRA','Vision writer • local model','2× latent upscaler • H3 3D Conv v1']


def frames(seconds):
    return min(MAX_FRAMES, max(MIN_FRAMES, MIN_FRAMES+FRAME_STEP*round((seconds*FPS-MIN_FRAMES)/FRAME_STEP)))


def timing(seconds):
    n=frames(seconds)
    return f'{n} frames at {FPS} FPS · {n/FPS:.2f} seconds on the H3 frame grid'


def picture(path):
    # Forge overrides Gradio's filepath cache. Keep keyframes in memory.
    # Return an independent copy so writer thumbnails never resize a render input.
    if isinstance(path, Image.Image):
        return ImageOps.exif_transpose(path).convert('RGB')
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).convert('RGB')


def split(files):
    first=next((picture(path) for kind,slot,path in files if kind=='image' and slot==0),None)
    return first,[picture(path) for kind,slot,path in files if kind=='image' and slot==1]


def prepare(mode,inputs):
    files=media(mode,inputs)
    if mode=='REF2VA':
        return None,[picture(p) for k,i,p in files if k=='image'],[p for k,i,p in files if k=='video'],[p for k,i,p in files if k=='audio']
    return (*split(files),[],[])


def format_prompt(mode,text,n,auto):
    text=text.strip()
    if not text:
        raise ValueError('Write a prompt or apply a draft first.')
    if not auto:
        return text
    if mode=='REF2VA':
        if 'detailed_description:' in text.lower() or 'subject_definitions:' in text.lower():
            return text
        return 'detailed_description: [Shot 1] '+text
    if 'integrated_multimodal_description:' not in text.lower():
        text='integrated_multimodal_description: [Shot 1] '+text
    if 'non_diegetic_music:' not in text.lower():
        text+='\n\nnon_diegetic_music: N/A'
    if 'target video' in text.lower() and 'picture' in text.lower():
        return text
    import re
    last=max([1]+[int(i) for i in re.findall(r'(?i)\[shot\s+(\d+)\]',text)])
    end=f'{n/FPS:.2f}'
    if mode=='FL2VA':
        return ('How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the '
                f'0.00-second mark of the target video; Picture 2 (from Shot {last}) aligns with the {end}-second mark of the target video.\n\n'+text)
    if mode=='I2VA':
        return 'For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.\n\n'+text
    if mode=='L2VA':
        return f'How the reference pictures align with the target video — <Picture 1> (from [Shot {last}]) aligns with the {end}-second mark of the target video.\n\n'+text
    return text


def choices(all_values,saved):
    from .storage import resolve_name
    results=[]
    for i,items in enumerate(all_values):
        items=sorted(set(items),key=str.casefold)
        if i==2:
            items=[x for x in items if not any(q in x.lower() for q in ('nvfp4','awq'))]
        if i>=5:
            items=[OFF]+[x for x in items if x!=OFF]
        value=resolve_name(saved[i],items)
        if not value and saved[i]:
            value=OFF if i>=5 else None
        elif not value:
            hints=('fl2va','ref2va','int8','video','audio','turbo','','','')
            matches=[x for x in items if hints[i] and hints[i] in x.lower()
                     and any(t in x.lower() for t in ('minimax','mmh3','h3_'))
                     and 'nvfp4' not in x.lower() and (i!=5 or 'fl2v' in x.lower())]
            if len(matches)==1:
                value=matches[0]
            elif i>=5:
                value=OFF
        results.append((items,value))
    return results
