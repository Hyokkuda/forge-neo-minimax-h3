from pathlib import Path
import re
from contextlib import contextmanager
from . import profiles,gguf_writer
from . import core,dialogue


def draft(mode,seconds,direction,model,inputs,spoken_language=""):
    from modules import paths_internal
    if not model or model==core.OFF:
        raise ValueError('Select a local vision writer in H3 settings. Refresh models after adding a Transformers folder or adding a GGUF and its matching mmproj.')
    from .catalog import writers
    folder=writers(Path(paths_internal.models_path)).get(model)
    if folder is None:
        raise ValueError('Select an installed writer folder after refreshing model lists.')
    files=core.media(mode,inputs)
    opts=profiles.get(model)
    from backend import memory_management
    from .preferences import read as instructions
    system=instructions(mode)
    content=[]
    for kind,slot,path in files:
        if kind!='image':
            content.append(dict(type='text',text=f'{kind} {slot+1} provided only to the renderer.'))
            continue
        image=core.picture(path)
        image.thumbnail((opts['image'],)*2)
        label=f'Picture {slot+1}' if mode=='REF2VA' else ['Opening frame','Closing frame'][slot]
        content.extend([dict(type='text',text=label),dict(type='image',image=image)])
    content.append(dict(type='text',text=f'Mode: {mode}\nDuration: {core.frames(seconds)/24:.2f} seconds\nDirection: {direction}'))
    messages=[dict(role='system',content=[dict(type='text',text=system)]),dict(role='user',content=content)]
    # Download and validate before evicting any image/video models from Forge.
    if folder.is_file():
        session=gguf_writer.worker(folder,opts,gguf_writer.prepare(folder))
    else:
        session=hf_worker(folder,opts)
    memory_management.unload_all_models()
    memory_management.soft_empty_cache()
    with session as generate:
        def compose():
            raw=generate(messages,opts['tokens'])
            text=re.sub(r'(?is)<think>.*?</think>', '',raw).strip()
            text=re.sub(r'(?i)^mode:.*?\n','',text).strip()
            text=re.sub(r'^\x60{3}[^\n]*\n','',text).strip().rstrip(chr(96)).strip()
            if not text or '<think>' in text:
                raise ValueError('Writer returned no final draft. Check its chat template and token budget.')
            return text
        def ask(instruction,words):
            return generate([dict(role='system',content=[dict(type='text',text=instruction)]),
                             dict(role='user',content=[dict(type='text',text=words)])],256)

        lines=dialogue.plan(direction,spoken_language,ask)
        messages[0]['content'][0]['text']+=dialogue.guidance(lines,spoken_language)
        result=compose()
        if lines:
            if not dialogue.positioned(result,lines):
                messages[0]['content'][0]['text']+='\nRequired correction: include all supplied dialogue tags in the action paragraph, with a speaker and delivery. Do not describe a silent pose.'
                result=compose()
            result=dialogue.enforce(result,lines)
        tags=dialogue.TAG.findall(result)
        status='Review the draft before replacing your prompt.'
        if tags:
            label='Check spoken lines before rendering:'
            if any(line.original_tag for line in lines):
                label='Tagged dialogue preserved verbatim. Review before rendering:'
            status=label+'\n'+'\n'.join(f'{lang} — {words}' for lang,words in tags)
        elif dialogue.QUOTES.search(direction) or dialogue.VOICE.search(direction):
            status='No spoken lines detected. Check your draft before applying. For speech, name the speaker and quote their words.'
        return result,status


@contextmanager
def hf_worker(folder,opts):
    import torch
    from transformers import AutoProcessor
    from backend import memory_management
    processor=AutoProcessor.from_pretrained(str(folder),local_files_only=True,trust_remote_code=False)
    device=memory_management.get_torch_device()
    loader=writer_loader(folder,device)
    net=None
    try:
        net=loader.from_pretrained(str(folder),local_files_only=True,
                trust_remote_code=False,use_safetensors=True,dtype=torch.float16,attn_implementation='sdpa').eval().to(device)
        def generate(chat,limit):
            batch=processor.apply_chat_template(chat,tokenize=True,add_generation_prompt=True,
                return_dict=True,return_tensors='pt',enable_thinking=False).to(device)
            with torch.inference_mode():
                greedy=limit==256 or opts['temperature']==0
                params=dict(do_sample=not greedy,max_new_tokens=limit,repetition_penalty=opts['repetition_penalty'])
                if not greedy:
                    params.update({k:opts[k] for k in ('temperature','top_p','top_k','min_p')})
                with torch.random.fork_rng(devices=[device] if device.type=='cuda' else []):
                    if opts['seed']>=0:
                        torch.random.default_generator.manual_seed(opts['seed'])
                        if device.type=='cuda':
                            with torch.cuda.device(device):
                                torch.cuda.manual_seed(opts['seed'])
                    out=net.generate(**batch,**params)
            return processor.batch_decode(out[:,batch['input_ids'].shape[-1]:],skip_special_tokens=True)[0].strip()

        yield generate
    finally:
        del net
        memory_management.soft_empty_cache()


def writer_loader(folder,device):
    import json
    import transformers
    config=json.loads((folder/'config.json').read_text(encoding='utf8'))
    kind=config.get('model_type','')
    if not kind.startswith('qwen') or not config.get('vision_config') or config.get('quantization_config'):
        raise ValueError('Choose an unquantized Qwen vision Transformers snapshot with vision_config.')
    if device.type=='cuda':
        import torch
        size=sum(p.stat().st_size for p in folder.glob('*.safetensors'))
        if size>torch.cuda.get_device_properties(device).total_memory:
            raise ValueError('Writer weights alone exceed GPU capacity. Select a smaller writer. For GGUF, register a separate writer using Link-GGUF.cmd.')
    if kind=='qwen3_vl':
        return transformers.Qwen3VLForConditionalGeneration
    for name in ('AutoModelForMultimodalLM','AutoModelForImageTextToText'):
        loader=getattr(transformers,name,None)
        if loader is not None:
            try:
                cfg=transformers.AutoConfig.from_pretrained(str(folder),local_files_only=True,trust_remote_code=False)
                if type(cfg) in loader._model_mapping:
                    return loader
            except (ValueError,KeyError):
                break
    raise ValueError(f'Installed Transformers {transformers.__version__} lacks a native vision loader for {kind}. Try Qwen3-VL Instruct.')
