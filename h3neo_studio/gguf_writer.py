"""Optional short-lived llama.cpp worker. Only the local owner can register paths."""
import base64
import contextlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import time
import tempfile

ROOT=Path(__file__).resolve().parents[1]
if __package__:
    from .storage import private
else:  # Link-GGUF.cmd
    from storage import private
CONFIG=private('gguf.local.json')
PART=re.compile(r'-(\d{5})-of-(\d{5})\.gguf$',re.I)

def config():
    if not CONFIG.exists():
        return {}
    return json.loads(CONFIG.read_text(encoding='utf-8-sig'))

def discover(folders):
    found={}
    try:
        paths=[Path(item['model']) for item in config().get('pairs',[])]
        for folder in set(folders):
            paths.extend(sorted(folder.rglob('*.gguf')))
        for p in paths:
            part=PART.search(p.name)
            if p.is_file() and 'mmproj' not in p.name.lower() and (not part or part[1]=='00001'):
                found.setdefault('GGUF · '+p.name,p)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print('[H3 writer] Check gguf.local.json:',exc)
    return found

def pair(model):
    part=PART.search(model.name)
    if part:
        if part[1]!='00001' or not 1<=int(part[2])<=999:
            raise ValueError('Choose shard 00001 of the GGUF.')
        for i in range(1,int(part[2])+1):
            path=model.with_name(model.name[:part.start(1)]+f'{i:05d}'+model.name[part.end(1):])
            if not path.is_file():
                raise ValueError('Missing shard '+path.name)
    for item in config().get('pairs',[]):
        if Path(item['model'])==model:
            proj=Path(item['projector'])
            if proj.is_file() and proj.suffix.lower()=='.gguf' and proj!=model:
                return proj
            raise ValueError('Missing registered projector. Run Link-GGUF.cmd again.')
    matches=[p for p in model.parent.glob('*.gguf') if 'mmproj' in p.name.lower()]
    def family(p):
        stem=re.sub(r'-\d{5}-of-\d{5}$','',p.stem.lower())
        stem=re.sub(r'^mmproj[-_. ]*','',stem)
        stem=re.sub(r'[-_. ](?:bf16|f16|f32|fp16|fp32|i?q\d[\w.-]*)$','',stem)
        return re.sub('[^a-z0-9]','',stem)
    exact=[p for p in matches if family(p)==family(model)]
    if len(exact)==1:
        return exact[0]
    if len(matches)==1 and (not family(matches[0]) or not family(matches[0]).startswith('qwen')
                            or family(model).startswith(family(matches[0]))):
        return matches[0]
    raise ValueError('No unique matching mmproj. Keep one writer and its matching projector in a separate folder, or use Link-GGUF.cmd for custom paths.')

def report(message):
    from .meter import meter
    meter.mark(message)
    print('[H3 writer] '+message,flush=True)

def prepare(model):
    from . import llama_runtime
    proj=pair(model)
    exe=llama_runtime.resolve(ROOT,config().get('server'),report)
    report('GGUF runtime ready · '+exe.name+' · '+proj.name)
    return exe,proj

def messages(chat):
    out=[]
    for msg in chat:
        blocks=[]
        for part in msg['content']:
            if part['type']=='image':
                buf=io.BytesIO()
                part['image'].convert('RGB').save(buf,'PNG')
                url='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
                blocks.append(dict(type='image_url',image_url=dict(url=url)))
            else:
                blocks.append(part)
        out.append(dict(role=msg['role'],content=blocks if any(b['type']=='image_url' for b in blocks)
                        else '\n'.join(b['text'] for b in blocks)))
    return out

@contextlib.contextmanager
def worker(model,opts,prepared=None):
    from http.client import HTTPConnection, HTTPException
    exe,proj=prepared or prepare(model)
    report('Loading '+model.name+' and vision projector')
    host='127.0.0.1'
    with socket.socket() as sock:
        sock.bind((host,0))
        port=sock.getsockname()[1]
    key=secrets.token_hex(24)
    def request(endpoint,data=None):
        client=HTTPConnection(host,port,timeout=600 if data else 2)
        try:
            client.request('POST' if data else 'GET',endpoint,
                json.dumps(data).encode() if data else None,
                {'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            response=client.getresponse()
            body=response.read().decode(errors='replace')
            if response.status!=200:
                if data:
                    raise ValueError('llama.cpp request failed: '+body[:650])
                return {}
            return json.loads(body)
        finally:
            client.close()
    args=[str(exe),'-m',str(model),'--mmproj',str(proj),'--no-webui','--host',host,'--port',str(port),
          '--api-key',key,'-c',str(opts['context']),'-np','1','--alias','h3writer','--jinja']
    if opts['layers']<0:
        args+=['--fit','on','--fit-target','2048']
    else:
        args+=['-ngl',str(opts['layers'])]
    if opts['cpu_projector']:
        args+=['--no-mmproj-offload']
    with tempfile.TemporaryFile() as log:
        child=subprocess.Popen(args,cwd=exe.parent,stdout=log,stderr=log,stdin=subprocess.DEVNULL,
                               creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            end=time.monotonic()+300
            while time.monotonic()<end:
                if child.poll() is not None:
                    log.seek(max(0,log.tell()-1400))
                    raise RuntimeError('llama.cpp failed to load this pair. '+log.read().decode(errors='replace').replace(key,'***'))
                try:
                    r=request('/v1/models')
                    if any(m.get('id')=='h3writer' for m in r.get('data',[])):
                        break
                except (HTTPException,OSError):
                    pass
                time.sleep(.4)
            else:
                raise TimeoutError('GGUF writer took over five minutes to start.')
            report('GGUF model loaded · writing the prompt')
            def generate(chat,limit):
                params={k:opts[k] for k in ('temperature','top_k','top_p','min_p','seed','dry_base','dry_multiplier','dry_allowed_length','dry_penalty_last_n')}
                if limit==256:
                    params.update(temperature=0,dry_multiplier=0)
                params.update(model='h3writer',messages=messages(chat),stream=False,max_tokens=limit,
                              repeat_penalty=opts['repetition_penalty'],chat_template_kwargs={'enable_thinking':False})
                choice=request('/v1/chat/completions',params)['choices'][0]
                if choice.get('finish_reason')=='length':
                    raise ValueError('GGUF answer hit its token limit. Increase output tokens or shorten instructions.')
                return choice['message']['content'] or ''
            yield generate
        finally:
            if child.poll() is None:
                child.terminate()
                try: child.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
