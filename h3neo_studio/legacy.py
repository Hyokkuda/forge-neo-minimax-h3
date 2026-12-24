"""Recover Forge H3's pre-Beta 3 text comments without guessing missing model settings."""
import json
import re
from . import core, editor

FOOTER = re.compile(r'(?im)^[ \t]*Steps:[ \t]*\d{1,4}[ \t]*,')
PAIR = re.compile(r'([\w .()/-]{1,80}):[ \t]*("(?:[^"\\]|\\.)*"|[^,\r\n]*)(?:,[ \t]*|$)')
LORA = re.compile(r'<lora:[^<>\r\n]{1,300}>',re.I)
SCHEMA = 'forge-neo-minimax-h3/legacy-text'


def read(tags, stream):
    for key in ('comment','parameters','description','prompt'):
        text = tags.get(key,'')
        if text and len(text) <= 256000:
            result = parse(text,stream)
            if result:
                result['original_tags'] = tags
                return result


def parse(text,stream):
    text = text.replace('\r\n','\n').replace('\r','\n').strip()
    footer = None
    for match in FOOTER.finditer(text):
        footer = match
    if not footer or len(text)-footer.start()>32768:
        return
    body = text[:footer.start()].strip()
    fields = {}
    for m in PAIR.finditer(text[footer.start():].replace('\n',' ')):
        value = m[2].strip()
        if value.startswith('"') and value.endswith('"'):
            try:
                value = json.loads(value)
            except ValueError:
                pass
        fields[m[1].strip().lower()] = value
    if not body or not ('h3 frames' in fields and 'seed' in fields and
                        ('h3 fps' in fields or fields.get('h3 output','').lower()=='video')):
        return
    data = dict(schema=SCHEMA,render_prompt=body)
    for name,key in [('seed','seed'),('steps','steps'),('h3 frames','native_frames'),
                     ('h3 fps','native_fps'),('h3 references','references'),
                     ('h3 reference videos','reference_videos'),('h3 reference audios','reference_audios')]:
        if re.fullmatch(r'\d{1,12}',fields.get(name,'')):
            data[key] = int(fields[name])
    if not data.get('native_frames') or 'seed' not in data:
        return
    for name,key in [('sampler','sampler'),('schedule type','scheduler'),('model','checkpoint'),
                     ('model hash','model_hash'),('version','forge_version')]:
        if fields.get(name):
            data[key] = fields[name]
    for name,key in [('cfg scale','cfg'),('shift','video_shift'),('h3 audio shift','audio_shift')]:
        if re.fullmatch(r'\d{1,5}(?:\.\d{1,12})?',fields.get(name,'')):
            data[key] = float(fields[name])
    for name,key in [('h3 first frame','first_frame'),('h3 last frame','last_frame'),('h3 audio','include_audio')]:
        value = fields.get(name,'').lower()
        if value in ('true','false'):
            data[key] = value=='true'
    mode = fields.get('h3 mode','').upper()
    if mode in core.MODES:
        data['studio_mode'] = mode
    elif any(data.get(k) for k in ('references','reference_videos','reference_audios')):
        data['studio_mode'] = 'REF2VA'
    elif not mode:
        data['studio_mode'] = {(True,True):'FL2VA',(True,False):'I2VA',
                               (False,True):'L2VA',(False,False):'T2VA'}[
            bool(data.get('first_frame')),bool(data.get('last_frame'))]
    size = re.fullmatch(r'(\d{1,5})\s*[xX×]\s*(\d{1,5})',fields.get('size',''))
    if size:
        w,h = map(int,size.groups())
        data.update(base_width=w,base_height=h,short_edge=str(min(w,h)))
    # Several slider positions produce the same count. Prefer whole seconds, then tenths.
    n = data['native_frames']
    if data.get('native_fps') == core.FPS:
        possible = [t/10 for t in range(10,151) if core.frames(t/10)==n]
        if possible:
            data['target_seconds'] = min(possible,key=lambda t:(not t.is_integer(),abs(t-n/core.FPS)))
    body,_,negative = body.partition('\nNegative prompt:')
    if negative.strip():
        data['negative_prompt'] = negative.strip()
    # Keep generated alignment and adapter tags in the original record only. H3 adds
    # them again from the current mode and active models when rendering.
    if editor.markers.search(body):
        body = editor.alignment.sub('',body,count=1).strip()
    data['prompt'] = LORA.sub('',body).strip()
    data['auto_format'] = bool(editor.markers.search(body))
    data.update(stream)
    return data


def video_track(start,end,boxes,read):
    """Read encoded size and average rate from a regular, self-contained MP4 track."""
    def child(bounds,name):
        return next(((a,b) for k,a,b in boxes(*bounds) if k==name),None)
    def number(bounds,offset,length=4):
        a,b = bounds
        if a+offset+length>b:
            raise ValueError('Short track field')
        return int.from_bytes(read(a+offset,length),'big')
    mdia = child((start,end),b'mdia')
    if not mdia:
        return {}
    handler = child(mdia,b'hdlr')
    if not handler or number(handler,8)!=int.from_bytes(b'vide','big'):
        return {}
    header = child(mdia,b'mdhd')
    media = child(mdia,b'minf')
    table = media and child(media,b'stbl')
    if not table:
        return {}
    result = {}
    desc = child(table,b'stsd')
    if desc:
        entry = next(boxes(desc[0]+8,desc[1]),None)
        if entry:
            w,h = number(entry[1:],24,2),number(entry[1:],26,2)
            if w and h:
                result.update(width=w,height=h)
    sizes = child(table,b'stsz')
    if sizes and header:
        count = number(sizes,8)
        v = number(header,0,1)
        if v in (0,1) and count:
            offset = 20 if v else 12
            scale = number(header,offset)
            duration = number(header,offset+4,8 if v else 4)
            result['frames'] = count
            # The movie header may include edit-list padding. Prefer sample timing.
            timing = child(table,b'stts')
            if timing:
                entries = number(timing,4)
                if 0 < entries <= 4096 and timing[1]-timing[0] >= 8 + entries*8:
                    import struct
                    samples = ticks = 0
                    for run,delta in struct.iter_unpack('>II',read(timing[0]+8,entries*8)):
                        samples += run
                        ticks += run*delta
                    if samples == count and ticks:
                        duration = ticks
            if scale and duration:
                rate = count*scale/duration
                if .01<=rate<=1000:
                    result['fps'] = round(rate) if abs(rate-round(rate))<.002 else round(rate,3)
    return result
