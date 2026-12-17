"""Per-shot media and adapter selection. No changes to Forge's image prompts."""
import base64
import html
import io
import math
import re
from pathlib import Path
from PIL import Image, ImageOps
from . import catalog, core


def slots(mode, values):
    if len(values)!=17:
        raise ValueError('Refresh the Forge page to load the new reference slots.')
    if mode!='REF2VA':
        return (*values[:2], [], [], [])
    groups=[]
    for kind,group in zip(('Picture','Video','Audio'),(values[2:11],values[11:14],values[14:])):
        used=[v for v in group if v is not None]
        if any(v is None for v in group[:len(used)]):
            raise ValueError(f'Fill {kind} {group.index(None)+1} first. Keep each group consecutive so prompt numbers stay correct.')
        groups.append(used)
    result=(None,None,*groups)
    core.media(mode,result)
    return result


def registry():
    import networks
    return networks.available_networks, getattr(networks,'available_network_aliases',{})


def tags(raw,turbo,existing):
    if not raw.strip():
        return ''
    names,aliases=registry()
    def key(name):
        item=names.get(name) or aliases.get(name)
        return getattr(item,'filename',None) or name.casefold()
    seen={key(n) for n in re.findall(r'<lora:([^:>]+)',existing,re.I)}
    if turbo and turbo!=core.OFF:
        seen.add(key(turbo))
    result=[]
    for line in raw.splitlines():
        if not line.strip():
            continue
        match=re.fullmatch(r'\s*<lora:([^:<>]+):([^:<>]+)>\s*',line,re.I)
        if not match:
            raise ValueError('Use one <lora:name:0.8> per line in Extra LoRAs.')
        name,weight=match.groups()
        if name not in names and name not in aliases:
            raise ValueError('Unknown LoRA • '+name+' • Refresh model lists in H3 settings.')
        if key(name) in seen:
            raise ValueError('Duplicate LoRA • '+name+' • Check Turbo, extra LoRAs and your prompt.')
        seen.add(key(name))
        if not math.isfinite(float(weight)):
            raise ValueError('Use a finite LoRA strength.')
        result.append(f'<lora:{name}:{float(weight):g}>')
    return ' '.join(result)


def thumb(filename):
    if not filename:
        return ''
    path=Path(filename)
    for ext in ('.preview.png','.png','.jpg','.jpeg','.webp','.preview.webp','.preview.jpg'):
        try:
            with Image.open(path.with_suffix(ext)) as im:
                im.thumbnail((240,240))
                buf=io.BytesIO()
                ImageOps.exif_transpose(im).convert('RGB').save(buf,'JPEG',quality=83)
                return '<img alt="" src="data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()+'">'
        except (OSError,ValueError,Image.DecompressionBombError):
            continue
    return ''


def cards(kind,query,all_names,page):
    try:
        if kind=='LoRA':
            items=registry()[0]
            index=5
        else:
            from modules import sd_models
            items=sd_models.checkpoints_list
            index=0
        matches=[]
        for name,obj in list(items.items()):
            path=getattr(obj,'filename','')
            if not all_names and not any(catalog.matches(i,name,path) for i in (index,index+1)):
                continue
            if query.casefold() in (name+' '+str(path)).casefold():
                matches.append((name,path))
        matches.sort(key=lambda item:item[0].casefold())
        last=max(1,(len(matches)+11)//12)
        page=max(1,min(int(page),last))
        content=[f'<div>{len(matches)} matches · Page {page} / {last}</div><div class="h3cards">']
        for name,path in matches[(page-1)*12:page*12]:
            label=html.escape(name,quote=True)
            image=thumb(path) or '<span>No preview</span>'
            content.append(f'<button type="button" data-h3-kind="{kind}" data-h3-name="{label}" title="{label}">{image}<b>{label}</b></button>')
        return ''.join(content)+'</div>',page
    except Exception as exc:
        return html.escape(str(exc)),1
