"""Lossless field editing where possible, with explicit raw mode for custom text."""
import re

REF=('subject_definitions','summary','retention_analysis')
COMMON=('overall_soundscape','non_diegetic_music')
BASE='integrated_multimodal_description'
DETAIL='detailed_description'
LABELS=('Subject definitions','Summary','Retention analysis','Scene, action and dialogue','Overall soundscape','Background music')
HINTS=('Map <Picture 1>, <Video 1> or <Audio 1> to the subjects and references.',
       '[reference generation] What is the intended result?',
       'Which details or sounds should carry over from each reference?',
       '[Shot 1] Describe what happens in playback order. Include camera motion and spoken lines.',
       'Wind in the trees, footsteps, the click of a latch. Use N/A for complete silence.',
       'Describe the score or leave blank for N/A.')
SPLIT='Separate fields'
RAW='All in one'
names=REF+(BASE,DETAIL)+COMMON
markers=re.compile(r'(?im)^[ \t]*(?:\*\*)?('+'|'.join(names)+r')\s*:(?:\*\*)?[ \t]*')
alignment=re.compile(r'(?i)^(?:How the reference pictures align with the target video|For the target video, at ).*?(?:\n|$)')

def fields(mode):
    return (REF+(DETAIL,) if mode=='REF2VA' else (BASE,))+COMMON

def parse(text):
    body=text.strip()
    if markers.search(body):
        body=alignment.sub('',body,count=1).strip()
    found=list(markers.finditer(body))
    parts={k:[] for k in REF+(BASE,)+COMMON}
    before=body[:found[0].start()] if found else body
    if before.strip():
        parts[BASE].append(before.strip())
    for idx,m in enumerate(found):
        key=m[1].lower()
        value=body[m.end():found[idx+1].start() if idx+1<len(found) else None].strip()
        if value:
            parts[BASE if key==DETAIL else key].append(value)
    return ['\n\n'.join(v) for v in parts.values()]

def compose(mode,values):
    data=[s.strip() for s in values]
    if not data[3]:
        raise ValueError('Describe the scene in the action field first.')
    if not re.match(r'(?i)^\[shot\s+1\]',data[3]):
        data[3]='[Shot 1] '+data[3]
    if not data[4]:
        data[4]='Natural ambience matching the scene.'
    if not data[5]:
        data[5]='N/A'
    if mode=='REF2VA':
        if not all(data[:3]):
            raise ValueError('Fill in subject definitions, summary and retention analysis for REF2VA, or switch to All in one.')
    else:
        data=data[3:]
    return '\n\n'.join(f'{k}: {v}' for k,v in zip(fields(mode),data))

def raw_copy(mode,values):
    # Partial drafts must survive switching views, even before validation.
    return '\n\n'.join(f'{k}: {v.strip()}' for k,v in zip(fields(mode),values if mode=='REF2VA' else values[3:]) if v.strip())

def instructions(mode):
    role={
      'T2VA':'Establish the subjects, setting and opening composition from the request.',
      'I2VA':'Start exactly from the opening picture and animate forward.',
      'FL2VA':'Connect opening and closing pictures with visible intermediate actions. If identical, return to the starting pose.',
      'L2VA':'Plan a plausible starting state and arrive at the supplied closing image.',
      'REF2VA':'Define only supplied references with labels such as <Picture 1>, <Video 1>, <Audio 1> and stable <Subject 1> IDs. Begin summary with a bracketed task such as [reference generation]. Specify what is retained or changed for each reference. Distinguish video visuals from its soundtrack. Do not guess the contents of unseen media.'}
    return ('Write an H3 video prompt only. Follow the requested actions, style, timing, camera, dialogue and sound. '
            'Use these headings exactly once, in order, each at the start of a line followed by a colon: '+', '.join(fields(mode))+'. '
            +role[mode]+' Write literal English in playback order. Keep the original language of quoted screen text, speech and lyrics. '
            'Start the scene description with [Shot 1]. Use a continuous shot unless cuts are requested. '
            'For each cut use [Shot 2] At 00:02.500, with increasing times inside the duration. '
            'Describe camera direction, speed and extent. For dialogue use stable speaker IDs (S1), (S2) and <d>[English] exact words</d> with the actual language. '
            'Preserve every requested spoken line. Infer the language from the words spoken, never from a character, setting or anime style. If explicitly asked to translate, use the requested target language. Never invent speech. Put audible in-scene music and speech with the action. Put ambience and physical sounds in overall_soundscape, N/A only for requested silence. '
            'Use non_diegetic_music for audience-only score, N/A if unrequested. No extra headings, alignment preamble or markdown.')
