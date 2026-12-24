import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from h3neo_studio import gguf_writer as gg, profiles

class LocalWriter(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.enterContext(patch.object(gg,'CONFIG',self.root/'gguf.local.json'))
        self.enterContext(patch.object(profiles,'STORE',self.root/'presets'))
        self.model=self.root/'Qwen4-35B-A3B-Unbound-Q4_K_M-00001-of-00002.gguf'
        self.second=self.root/self.model.name.replace('00001','00002')
        self.proj=self.root/'mmproj-Qwen4-35B-A3B-Unbound-BF16.gguf'
        for p in (self.model,self.second,self.proj):
            p.touch()
    def test_pair(self):
        self.assertEqual(list(gg.discover([self.root]).values()),[self.model])
        self.assertEqual(gg.pair(self.model),self.proj)
        self.second.unlink()
        with self.assertRaisesRegex(ValueError,'Missing shard'):
            gg.pair(self.model)
    def test_multiple(self):
        other=self.root/'mmproj-Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-BF16.gguf'
        other.touch()
        model=self.root/'Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-Q4_K_P.gguf'
        model.touch()
        self.assertEqual(gg.pair(model),other)
        self.assertEqual(gg.pair(self.model),self.proj)
        duplicate=self.root/other.name.replace('BF16','F16')
        duplicate.touch()
        with self.assertRaises(ValueError):
            gg.pair(model)
        gg.CONFIG.write_text(json.dumps(dict(pairs=[dict(model=str(model),projector=str(other))])))
        self.assertEqual(gg.pair(model),other)
        self.assertEqual(len(gg.discover([])),1)
    def test_prefs(self):
        key='GGUF · '+self.model.name
        opts=profiles.get(key)
        self.assertEqual(opts['dry_multiplier'],.8)
        self.assertTrue(opts['cpu_projector'])
        opts['top_k']=33
        profiles.save(key,*[opts[k] for k in profiles.KEYS])
        self.assertEqual(profiles.get(key)['top_k'],33)
        self.assertEqual(profiles.get('Huihui')['temperature'],0)
        with self.assertRaises(ValueError):
            profiles.validate(dict(opts,temperature=float('nan')))
    @unittest.skipIf(os.name=='nt','POSIX fake executable')
    def test_http(self):
        exe=self.root/'llama-server'
        exe.write_text("""#!/usr/bin/env python3
import sys,json
if "--version" in sys.argv: sys.exit(0)
from http.server import HTTPServer, BaseHTTPRequestHandler
def flag(k):return sys.argv[sys.argv.index(k)+1]
assert flag('--mmproj').startswith('/') and '--no-webui' in sys.argv
class Handler(BaseHTTPRequestHandler):
    def emit(self,obj):
        assert self.headers['Authorization']=='Bearer '+flag('--api-key')
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())
    def do_GET(self):self.emit(dict(data=[dict(id='h3writer')]))
    def do_POST(self):
        data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert data['messages'][0]['content'][0]['image_url']['url'].startswith('data:image/png')
        assert data['dry_allowed_length']==16 and data['top_p']==.8
        self.emit(dict(choices=[dict(message=dict(content='draft'))]))
HTTPServer(('127.0.0.1',int(flag('--port'))),Handler).serve_forever()
""")
        exe.chmod(0o700)
        gg.CONFIG.write_text(json.dumps(dict(server=str(exe))))
        with gg.worker(self.model,profiles.defaults('GGUF · Qwen4')) as generate:
            self.assertEqual(generate([dict(role='user',content=[dict(type='image',image=Image.new('RGB',(12,10)))])],4096),'draft')
