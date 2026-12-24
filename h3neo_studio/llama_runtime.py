"""Private, versioned, on-demand llama.cpp runtime for Windows x64."""
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
import threading
import zipfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

TAG='b13368'
REPO='ggml-org/llama.cpp'
META=f'https://api.github.com/repos/{REPO}/releases/tags/{TAG}'
BASE=f'https://github.com/{REPO}/releases/download/{TAG}/'
LOCK=threading.Lock()
MAX=2*1024**3
EXE='llama-server.exe'
HOSTS={'api.github.com','github.com','release-assets.githubusercontent.com',
       'objects.githubusercontent.com','github-releases.githubusercontent.com'}

def check_url(url):
    p=urlsplit(url)
    if p.scheme!='https' or p.hostname not in HOSTS or p.port not in (None,443) or p.username:
        raise ValueError('Unexpected llama.cpp download location.')
    return url

class Redirects(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return super().redirect_request(req,fp,code,msg,headers,check_url(newurl))

def fetch(url):
    from . import __version__
    req=Request(check_url(url),headers={'User-Agent':f'Forge-Neo-H3-Writer/{__version__}'})
    return build_opener(Redirects).open(req,timeout=75)

def assets(cuda):
    if cuda:
        return [f'llama-{TAG}-bin-win-cuda-12.4-x64.zip','cudart-llama-bin-win-cuda-12.4-x64.zip']
    return [f'llama-{TAG}-bin-win-cpu-x64.zip']

def manifest(cuda):
    with fetch(META) as res:
        info=json.loads(res.read(4*1024**2))
    if info['tag_name']!=TAG or info.get('draft'):
        raise ValueError('Unexpected llama.cpp release metadata.')
    out=[]
    for name in assets(cuda):
        asset=next((a for a in info['assets'] if a['name']==name),{})
        digest=asset.get('digest') or ''
        if (asset.get('browser_download_url')!=BASE+name or not 0<asset.get('size',0)<MAX
                or not re.fullmatch('sha256:[0-9a-f]{64}',digest)):
            raise ValueError('Missing verified GitHub asset for '+name)
        out.append((name,asset['size'],digest[7:]))
    return out

def download(folder,spec,report):
    name,size,expected=spec
    target=folder/name
    total=0
    last=-1
    h=hashlib.sha256()
    with fetch(BASE+name) as response,target.open('xb') as f:
        while chunk:=response.read(1024*1024):
            total+=len(chunk)
            if total>size:
                raise ValueError('Unexpected length for '+name)
            h.update(chunk)
            f.write(chunk)
            pct=100*total//size
            if pct//5!=last:
                report(f'{name} · {pct}% ({total/1048576:.0f}/{size/1048576:.0f} MiB)')
                last=pct//5
    if total!=size or h.hexdigest()!=expected:
        raise ValueError('Incomplete or incorrect download for '+name)
    return target

def unpack(archive,stage):
    with zipfile.ZipFile(archive) as z:
        if sum(i.file_size for i in z.infolist())>2*MAX:
            raise ValueError('Unexpected runtime archive size.')
        for i in z.infolist():
            parts=i.filename.replace('\\','/').split('/')
            if '..' in parts or ':' in i.filename or not parts[0]:
                raise ValueError('Unexpected archive path.')
            name=parts[-1]
            if i.is_dir() or not re.fullmatch(r'[A-Za-z0-9_+. -]+',name):
                continue
            lower=name.lower()
            if not (lower==EXE or lower.endswith('.dll') or lower.startswith(('license','notice','copying'))):
                continue
            if lower.startswith(('license','notice','copying')):
                name=archive.stem+'-'+name
            dest=stage/name
            if dest.exists():
                if dest.read_bytes()!=z.read(i):
                    raise ValueError('Duplicate runtime file '+name)
                continue
            with z.open(i) as src,dest.open('xb') as dst:
                shutil.copyfileobj(src,dst,1024*1024)

def probe(exe):
    try:
        proc=subprocess.run([str(exe),'--version'],cwd=exe.parent,stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except (OSError,subprocess.TimeoutExpired) as exc:
        raise RuntimeError('Could not start llama.cpp. Check its companion DLLs. '+str(exc)) from exc
    if proc.returncode:
        raise RuntimeError(f'llama.cpp startup failed (0x{proc.returncode & 0xffffffff:08X}). Check its Windows DLLs. '
                           +proc.stdout[-400:].decode(errors='replace'))

def install(base,cuda,report):
    base.mkdir(parents=True,exist_ok=True)
    target=base/(TAG+('-cuda12' if cuda else '-cpu'))
    exe=target/EXE
    with LOCK:
        if exe.is_file():
            probe(exe)
            return exe
        if os.environ.get('H3_GGUF_OFFLINE')=='1':
            raise RuntimeError('Automatic GGUF setup is offline. Supply a local llama.cpp installation.')
        report('Checking official llama.cpp '+TAG+' download sizes and checksums')
        try:
            specs=manifest(cuda)
            with tempfile.TemporaryDirectory(dir=base,prefix='install-') as tmp:
                stage=Path(tmp)/'bin'
                stage.mkdir()
                for spec in specs:
                    archive=download(Path(tmp),spec,report)
                    unpack(archive,stage)
                    archive.unlink()
                if not (stage/EXE).is_file():
                    raise ValueError('The runtime package did not include '+EXE)
                if cuda and not all(any(stage.glob(p)) for p in ('cudart*.dll','cublas*.dll','ggml-cuda*.dll')):
                    raise ValueError('The CUDA package is missing GPU libraries.')
                report('Checking llama.cpp startup before loading the writer')
                probe(stage/EXE)
                stage.rename(target)
        except Exception as exc:
            raise RuntimeError(f'GGUF setup failed before loading the model. {exc} '
                    'Check disk space and access to GitHub releases, then retry Write draft. '
                    'For offline setup see docs/GUIDE.md.') from exc
        return exe

def resolve(root,configured,report):
    name=EXE if os.name=='nt' else 'llama-server'
    # Only use administrator/user-chosen binaries, never executables found among uploaded models.
    paths=[root/'tools'/'llama.cpp'/name]
    if configured:
        paths.insert(0,Path(configured))
    for exe in paths:
        if exe.is_absolute() and exe.name.lower()==name and exe.is_file():
            probe(exe)
            return exe
    if os.name!='nt' or platform.machine().lower() not in ('amd64','x86_64'):
        raise RuntimeError('Automatic GGUF setup supports Windows x64. Install llama-server in tools/llama.cpp on this platform.')
    import torch
    cuda=bool(torch.cuda.is_available() and torch.version.cuda)
    return install(root/'tools'/'h3-runtime',cuda,report)
