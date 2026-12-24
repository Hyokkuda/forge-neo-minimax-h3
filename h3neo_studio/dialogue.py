"""Preserve spoken words independently of the visual writer's wording."""
import re
from dataclasses import dataclass
from . import editor

QUOTES=re.compile(r'''"([^"\n]+)"|“([^”\n]+)”|«([^»\n]+)»|「([^」\n]+)」|『([^』\n]+)』|‘([^’\n]+)’|(?<!\w)'([^'\n]+)'(?!\w)''')
TAG=re.compile(r'<d>\s*\[([^\]]+)\]\s*(.*?)\s*</d>',re.I|re.S)
LANGS={
    'English':'english|anglais|inglés|ingles|英语|英文|英語',
    'French':'french|français|francais|francés|法语|法文|フランス語',
    'Spanish':'spanish|espagnol|español|西班牙语|スペイン語',
    'Japanese':'japanese|japonais|japonés|日语|日文|日本語',
    'Chinese':'chinese|mandarin|chinois|chino|中文|汉语|普通话|中国語',
    'German':'german|allemand|alemán|deutsch',
    'Italian':'italian|italien|italiano',
    'Portuguese':'portuguese|portugais|português',
    'Korean':'korean|coréen|한국어|韩语',
    'Russian':'russian|russe|русский',
    'Arabic':'arabic|arabe|العربية',
}
ALIASES={word.casefold():key for key,names in LANGS.items() for word in names.split('|')}
LANG=r'(?:'+'|'.join(map(re.escape,ALIASES))+r')'
SPELL=re.compile(r"[A-Za-z][A-Za-z -]{0,38}")
VOICE=re.compile(r'\b(?:says?|asks?|lines?|dialogue|speaks?|speaking|replies|reply|whispers?|yells?|shouts?|sings?|taunts?|dit|demande|répond|dice|diga|pregunta)\b|说|问|喊|話す|言う|セリフ',re.I)
SCREEN=re.compile(r'\b(?:sign|title|label|caption|subtitle|shirt|banner|text|poster|logo|screen|headline|reads|written|spells?|called|named)\b|看板|字幕|写着',re.I)
NO_SPEECH=re.compile(r'\b(?:no (?:dialogue|speech|speaking)|without (?:speaking|dialogue)|never says|does not say|do not say|silent video)\b',re.I)


@dataclass(frozen=True)
class Line:
    source:str
    language:str
    words:str
    original_tag:str=""

    def tag(self):
        return self.original_tag or f'<d>[{self.language}] {self.words}</d>'


def language(value):
    clean=value.strip().strip('"').strip()
    if clean.casefold() in ALIASES:
        return ALIASES[clean.casefold()]
    if not SPELL.fullmatch(clean) or clean.lower() in ('unknown','none','auto','other','unsure'):
        raise ValueError('Could not identify speech language. Enter the language name in Spoken language.')
    return clean.title()


def detect(words,ask):
    if re.search('[ぁ-ヿ]',words): return 'Japanese'
    if re.search('[가-힣]',words): return 'Korean'
    if re.search('[一-鿿]',words) and re.search('[说爱吗这你们我了的好请谢]',words): return 'Chinese'
    for name,pattern in [
        ('French',r"\b(?:je|veux|bonjour|merci|vous|suis|baguette|salut|une|pourquoi|avec)\b|\bj['’]"),
        ('Spanish',r'¿|¡|\b(?:hola|gracias|quiero|mucho|amo|estás|buscando|eres|buenos)\b'),
        ('English',r"\b(?:i|you|your|this|that|looking|what|why|hello|love|please|thanks|the|here)\b")]:
        if re.search(pattern,words,re.I): return name
    return language(ask('Identify the spoken language of the following text. Return only its English language name. No explanation.',words))


def explicit(before,after):
    found=re.match(r'^[\s,.:!?—-]*(?:in|into|en|auf|em)\s+('+LANG+r')\b',after,re.I)
    if not found:
        found=re.search(r'(?:\b(?:in|into|en|auf|em)\s+|用)('+LANG+r')(?:[\s,:：—-]|说|問|问|言う)*$',before,re.I)
    if not found and VOICE.search(before):
        found=re.search(r'\b(?:in|into|en)\s+('+LANG+r')\b',before,re.I)
    return language(found[1]) if found else ''


def plan(direction,override,ask):
    """A hand-authored H3 speech tag is already the requested final utterance."""
    lines=[]
    offset=0
    for tag in TAG.finditer(direction):
        fragment=direction[offset:tag.start()]
        if re.search(r'</?d>',fragment+tag[1]+tag[2],re.I) or not tag[1].strip() or not tag[2].strip():
            raise ValueError('Check the dialogue tags. Use <d>[English] Your line here.</d> for each line.')
        lines.extend(_quoted(fragment,override,ask))
        words=tag[2]
        lines.append(Line(words,tag[1].strip(),words,tag[0]))
        offset=tag.end()
    tail=direction[offset:]
    if re.search(r'</?d>',tail,re.I):
        raise ValueError('Incomplete dialogue tag. Use <d>[English] Your line here.</d>.')
    lines.extend(_quoted(tail,override,ask))
    return lines


def _quoted(direction,override,ask):
    lines=[]
    override=override.strip()
    matches=list(QUOTES.finditer(direction))
    for i,m in enumerate(matches):
        words=next(x for x in m.groups() if x is not None).strip()
        if not words: continue
        before=direction[matches[i-1].end() if i else 0:m.start()].rstrip()[-160:]
        after=direction[m.end():matches[i+1].start() if i+1<len(matches) else None][:120]
        clause=re.split(r'[.!?。！？\n]',before)[-1]
        cues=list(VOICE.finditer(clause))
        visible=list(SCREEN.finditer(clause))
        if NO_SPEECH.search(clause) or (visible and (not cues or visible[-1].start()>cues[-1].start())):
            continue
        target=explicit(clause,after)
        if not (cues or target or override or VOICE.search(after[:32]) or direction.strip()==m[0]):
            verdict=ask('Is the indicated quote spoken or sung in the requested video? Exclude titles, screen text, names and examples. Respond only YES or NO.',direction+'\nQuote: '+words)
            if not verdict.strip().upper().startswith('YES'): continue
        if not target and not override:
            other=re.match(r'^[, .!?]*(?:in|into|en)\s+([A-Z][a-z]+)\b',after)
            if other:
                candidate=ask('If the following request explicitly specifies a spoken target language for this quote, return only its English name. Otherwise return NONE.',direction+'\nQuote: '+words)
                if candidate.strip().upper()!='NONE':
                    target=language(candidate)
        source=detect(words,ask)
        target=language(override) if override else (target or source)
        spoken=words
        if target.casefold()!=source.casefold():
            spoken=ask(f'Translate this single spoken line from {source} into {target}. Output ONLY the natural translation. Keep names and tone. No notes or tags.',words).strip().strip('"“”«»「」').strip()
            if not spoken or spoken.casefold()==words.casefold() or re.search(r'[\n<>]',spoken):
                raise ValueError(f'Could not translate the line into {target}. Enter the translated words directly.')
            if detect(spoken,ask).casefold()!=target.casefold():
                raise ValueError(f'Translation did not match {target}. Check the line or supply the translated words.')
        lines.append(Line(words,target,spoken))
    return lines


def guidance(lines,override):
    if lines:
        return ('\nThe following speech is required in the scene description, in order. Copy each tag exactly once. '
                'Keep the exact spellings of names, phonetic spellings, pauses and punctuation. '
                'Use the requested speakers, gestures and delivery. Show natural mouth movement. '
                'Do not repeat the text outside the tags.\n'+'\n'.join(l.tag() for l in lines))
    return ('\nIf speech is requested, use '+override.strip()+'.' if override.strip() else '')


def positioned(result,lines):
    """Only replace text in place when every line has a slot in the action field."""
    scene=editor.parse(result)[3]
    tags=list(TAG.finditer(scene))
    if len(tags)!=len(lines) or len(TAG.findall(result))!=len(lines):
        return False
    if re.search(r'</?d>',TAG.sub('',result),re.I):
        return False
    expected=[x.words for x in lines]
    for i,tag in enumerate(tags):
        if re.search(r'</?d>',tag[1]+tag[2],re.I):
            return False
        if tag[2] in expected and tag[2]!=expected[i]:
            return False
    return True


def enforce(result,lines):
    if not lines: return result
    body=editor.parse(result)
    scene=body[3]
    tags=list(TAG.finditer(scene))
    if len(tags)==len(lines):
        if not positioned(result,lines):
            raise ValueError('Check the speaker order and dialogue tags before rendering. Please retry.')
        ordered=iter(lines)
        scene=TAG.sub(lambda _:next(ordered).tag(),scene)
    elif len(lines)==1 and not tags:
        line=lines[0]
        if re.search(r'</?d>|\b(?:silent|silently|without speaking|no dialogue|mouth stays closed)\b',scene,re.I):
            raise ValueError('Draft conflicts with the requested speech. Regenerate or clarify the speaker.')
        for word in (line.words,line.source):
            if word in scene:
                scene=scene.replace(word,line.tag(),1)
                break
        else:
            scene+=' The speaker (S1) says with synchronized lip movement: '+line.tag()
    else:
        raise ValueError('The writer missed or added a spoken line. Specify each speaker and try again.')
    if not body[3] or len(TAG.findall(scene))!=len(lines):
        raise ValueError('Invalid dialogue in the draft. Please retry.')
    key=editor.DETAIL if re.search(r'(?im)^detailed_description:',result) else editor.BASE
    body[3]=scene
    if key==editor.DETAIL and not all(body[:3]):
        raise ValueError('The draft is missing REF2VA reference fields. Check the reference instructions and retry.')
    final=editor.raw_copy('REF2VA' if key==editor.DETAIL else 'T2VA',body)
    if [t[0] for t in TAG.finditer(final)]!=[line.tag() for line in lines] or not positioned(final,lines):
        raise ValueError('The writer did not preserve the requested dialogue. Check the draft and retry.')
    return final
