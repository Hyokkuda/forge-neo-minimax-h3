"""Video Info. Uploaded metadata is untrusted text, never executable or a model path."""
from html import escape
import json
import re
from . import core, editor, video_info, legacy

TOKENS = re.compile(r'(<(?:/?d|lora:[^<>\n]{1,300}|(?:picture|audio|video|subject) \d+)>|\[shot \d+\])', re.I)


def highlight(text):
    return ''.join('<span>'+escape(v)+'</span>' if i % 2 else escape(v)
                   for i, v in enumerate(TOKENS.split(text[:64000]))) + ('…' if len(text)>64000 else '')


def rows(data):
    def size(prefix):
        w, h = data.get(prefix+'width'), data.get(prefix+'height')
        if type(w) is int and type(h) is int:
            return f'{w} × {h}'
    yield 'Mode', data.get('studio_mode', data.get('mode'))
    for k,label in [('steps','Steps'),('sampler','Sampler'),('scheduler','Schedule type'),
                    ('cfg','CFG scale'),('seed','Seed')]:
        yield label,data.get(k)
    yield 'Size',size('')
    yield 'Base size',size('base_')
    yield 'Frame rate',str(data['fps'])+' FPS' if type(data.get('fps')) in (int,float) else None
    yield 'Frames',data.get('frames')
    if data.get('schema')==legacy.SCHEMA:
        yield 'Generated frames',data.get('native_frames')
        yield 'Generated FPS',data.get('native_fps')
        yield 'Model hash',data.get('model_hash')
        yield 'Forge version',data.get('forge_version')
    duration_label='Equivalent seconds' if data.get('schema')==legacy.SCHEMA else 'Target seconds'
    for k,label in [('target_seconds',duration_label),('aspect','Aspect'),
                    ('checkpoint','Model'),('latent_upscaler','Latent upscaler')]:
        yield label,data.get(k)
    modules = data.get('modules')
    if isinstance(modules,list):
        yield from zip(('Text encoder','Video VAE','Audio VAE'),modules)
    rendered=data.get('render_prompt')
    if isinstance(rendered,str):
        tags=re.findall(r'<lora:[^<>\n]{1,300}>',rendered,re.I)
        if tags:
            yield 'LoRAs','  '.join(tags)
    if 'enhanced_refinement' in data:
        yield 'Tiled refinement',bool(data['enhanced_refinement'])
    for k,label in [('video_shift','Video shift'),('audio_shift','Audio shift'),('include_audio','Audio'),
                    ('references','Pictures'),('reference_videos','Videos'),('reference_audios','Audio references'),
                    ('memory_saver','Memory saver'),('sparse_attention','Sparse attention'),
                    ('frame_upscaler','Frame upscaler'),('upscale_by','Upscale by'),
                    ('interpolation','Interpolation'),('sharpen','Sharpening'),('h264_crf','H.264 CRF'),
                    ('version','MiniMax H3')]:
        yield label,data.get(k)


def panel(summary, prompt, data):
    parts=[]
    labels=list(editor.LABELS)
    labels[3]='Video prompt'
    for title,body in zip(labels,editor.parse(prompt)):
        if body:
            parts.append(f'<div class="vi-label">{title}</div><div class="vi-prompt">{highlight(body)}</div>')
    if data.get('schema')==legacy.SCHEMA:
        parts.append('<div class="vi-note">Legacy Forge H3 · Size and frame rate describe the MP4. '
                     'Equivalent seconds reproduce the generated frame count. Check LoRAs and reference files before rendering.</div>')
    if not prompt or 'schema' not in data:
        parts.append('<div class="vi-note">'+escape(summary[:500])+'</div>')
    table=[]
    for label,value in rows(data):
        if type(value) not in (int,float,str,bool) or value=='':
            continue
        if type(value) is bool:
            value='Yes' if value else 'No'
        cls=' class="vi-model"' if label=='Model' else ''
        table.append(f'<tr><th scope="row"{cls}>{label}</th><td>{escape(str(value)[:1000])}</td></tr>')
    if table:
        parts.append('<table aria-label="Generation settings"><tbody>'+''.join(table)+'</tbody></table>')
    return '<div class="vi-sheet" tabindex="0">'+''.join(parts)+'</div>'


def transferable(prompt, data):
    # Explicit allowlist. Never select weights, paths or reference files from metadata.
    if not prompt.strip() or len(prompt)>64000:
        return {}
    result={'prompt':prompt}
    for k,allowed in [('studio_mode',core.MODES),('sampler',('Res Multistep','Euler')),
                      ('aspect',('Auto','16:9','9:16','4:3','3:4','1:1','21:9'))]:
        if data.get(k) in allowed:
            result[k]=data[k]
    if str(data.get('short_edge')) in ('384','512','640','768'):
        result['short_edge']=str(data['short_edge'])
    for k,lo,hi in [('seed',0,4294967295),('steps',1,60),('target_seconds',1,15),
                    ('video_shift',.1,30),('audio_shift',.1,15),('h264_crf',1,30)]:
        value=data.get(k)
        if type(value) in (int,float) and lo<=value<=hi:
            if k in ('steps','seed','h264_crf') and int(value)!=value:
                continue
            result[k]=str(int(value)) if k=='seed' else value
    for k in ('auto_format','include_audio','sharpen'):
        if type(data.get(k)) is bool:
            result[k]=data[k]
    if data.get('fps') in (24,48):
        result['smooth']=data['fps']==48
    return result


def present(kind, video, legacy_file):
    source=video if kind=='Video' else legacy_file
    summary,prompt,raw=video_info.inspect_video(source)
    data={}
    if raw:
        try:
            decoded=json.loads(raw)
            if isinstance(decoded,dict):
                data=decoded
        except (ValueError,RecursionError):
            pass
    eligible=data.get('schema') in (video_info.SCHEMA,legacy.SCHEMA) or (kind=='Legacy JSON' and data)
    state=transferable(prompt,data) if eligible else {}
    return panel(summary,prompt,data),prompt,raw,state
