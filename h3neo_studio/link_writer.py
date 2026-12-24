"""Local console only. Forge never accepts an executable from an HTTP request."""
from gguf_writer import CONFIG, PART, config
from pathlib import Path
import json
import os

def choose(label,pattern):
    while True:
        value=input(label+' (drag file here and press Enter): ').strip().strip('"')
        path=Path(value).resolve()
        if path.is_file() and path.match(pattern):
            return path
        print('Expected an existing '+pattern+' file.')

def main():
    data=config()
    if not Path(data.get('server','')).is_file() or input('Change llama-server? [y/N] ').lower()=='y':
        data['server']=str(choose('Trusted llama-server executable','llama-server.exe'))
    while True:
        model=choose('Writer weights (first shard for split models)','*.gguf')
        part=PART.search(model.name)
        if 'mmproj' in model.name.lower() or (part and part[1]!='00001'):
            print('Select the main model or shard 00001.')
            continue
        proj=choose('Matching mmproj','*.gguf')
        if proj==model:
            continue
        data['pairs']=[p for p in data.get('pairs',[]) if Path(p['model'])!=model]
        data['pairs'].append(dict(model=str(model),projector=str(proj)))
        CONFIG.parent.mkdir(parents=True,exist_ok=True)
        tmp=CONFIG.with_suffix('.tmp')
        tmp.write_text(json.dumps(data,indent=2),encoding='utf8')
        os.replace(tmp,CONFIG)
        if input('Add another pair? [y/N] ').lower()!='y':
            break
    print('In H3 settings, refresh model lists and select the GGUF vision writer.')
if __name__=='__main__':
    main()
