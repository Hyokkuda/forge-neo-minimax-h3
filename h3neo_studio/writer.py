from pathlib import Path
import gc
from . import core,dialogue


def draft(mode,seconds,direction,model,inputs,spoken_language=""):
    from modules import paths_internal
    if not model or model==core.OFF:
        raise ValueError('Select a local Qwen3-VL Instruct folder under H3 models. Place each complete Qwen3-VL Instruct model in its own folder under models/MiniMax-H3/writer/ and refresh.')
    root=(Path(paths_internal.models_path)/'MiniMax-H3'/'writer').resolve()
    folder=(root/model).resolve()
    if folder.parent!=root or not (folder/'config.json').is_file():
        raise ValueError('Choose a complete local Transformers model folder.')
    files=core.media(mode,inputs)
    import torch
    from transformers import AutoProcessor, Qwen3VLForConditionalGeneration
    from backend import memory_management
    from .editor import instructions
    system=instructions(mode)
    content=[]
    for kind,slot,path in files:
        if kind!='image':
            content.append(dict(type='text',text=f'{kind} {slot+1} provided only to the renderer.'))
            continue
        image=core.picture(path)
        image.thumbnail((768,768))
        label=f'Picture {slot+1}' if mode=='REF2VA' else ['Opening frame','Closing frame'][slot]
        content.extend([dict(type='text',text=label),dict(type='image',image=image)])
    content.append(dict(type='text',text=f'Mode: {mode}\nDuration: {core.frames(seconds)/24:.2f} seconds\nDirection: {direction}'))
    messages=[dict(role='system',content=[dict(type='text',text=system)]),dict(role='user',content=content)]
    processor=AutoProcessor.from_pretrained(str(folder),local_files_only=True,trust_remote_code=False)
    device=memory_management.get_torch_device()
    memory_management.unload_all_models()
    net=None
    try:
        net=Qwen3VLForConditionalGeneration.from_pretrained(str(folder),local_files_only=True,
                use_safetensors=True,torch_dtype=torch.float16,attn_implementation='sdpa').eval().to(device)
        def generate(chat,limit):
            batch=processor.apply_chat_template(chat,tokenize=True,add_generation_prompt=True,
                return_dict=True,return_tensors='pt').to(device)
            with torch.inference_mode():
                out=net.generate(**batch,do_sample=False,max_new_tokens=limit)
            return processor.batch_decode(out[:,batch['input_ids'].shape[-1]:],skip_special_tokens=True)[0].strip()

        def ask(instruction,words):
            return generate([dict(role='system',content=[dict(type='text',text=instruction)]),
                             dict(role='user',content=[dict(type='text',text=words)])],256)

        lines=dialogue.plan(direction,spoken_language,ask)
        messages[0]['content'][0]['text']+=dialogue.guidance(lines,spoken_language)
        result=generate(messages,768)
        if lines:
            found=[(l.strip(),t.strip()) for l,t in dialogue.TAG.findall(result)]
            if found!=[(l.language,l.words) for l in lines]:
                messages[0]['content'][0]['text']+='\nRequired correction: include all supplied dialogue tags in the action paragraph, with a speaker and delivery. Do not describe a silent pose.'
                result=generate(messages,768)
            result=dialogue.enforce(result,lines)
        tags=dialogue.TAG.findall(result)
        status='Review the draft before replacing your prompt.'
        if tags:
            status='Check spoken lines before rendering:\n'+'\n'.join(f'{lang} — {words}' for lang,words in tags)
        elif dialogue.QUOTES.search(direction) or dialogue.VOICE.search(direction):
            status='No spoken lines detected. Check your draft before applying. For speech, name the speaker and quote their words.'
        return result,status
    finally:
        del net
        memory_management.soft_empty_cache()
