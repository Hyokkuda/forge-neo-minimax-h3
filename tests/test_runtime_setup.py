import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch, Mock
import zipfile

from h3neo_studio import llama_runtime as rt, gguf_writer, writer

def archive(names):
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w') as z:
        for name in names:
            z.writestr(name,b'fixture')
    return buffer.getvalue()

class RuntimeTest(unittest.TestCase):
    def setUp(self):
        self.folder=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ,H3_GGUF_OFFLINE='0'))
        self.data={}
        self.info={'tag_name':rt.TAG,'assets':[]}
        for name in rt.assets(True)+rt.assets(False):
            content=archive(['cuda/cublas64_12.dll','cuda/cudart64_12.dll'] if name.startswith('cudart')
                            else ['bin/llama-server.exe','bin/ggml-cuda.dll','bin/other.exe','bin/llama.dll'])
            url=rt.BASE+name
            self.data[url]=content
            self.info['assets'].append(dict(name=name,size=len(content),digest='sha256:'+hashlib.sha256(content).hexdigest(),browser_download_url=url))
        def fetch(url):
            if url==rt.META:
                return io.BytesIO(json.dumps(self.info).encode())
            return io.BytesIO(self.data[url])
        self.fetch=self.enterContext(patch.object(rt,'fetch',side_effect=fetch))
        self.check=self.enterContext(patch.object(rt,'probe'))
        self.report=Mock()

    def test_auto_cuda_then_offline(self):
        exe=rt.install(self.folder,True,self.report)
        self.assertEqual(self.fetch.call_count,3)
        self.assertTrue(exe.exists())
        self.assertTrue((exe.parent/'cublas64_12.dll').exists())
        self.assertFalse((exe.parent/'other.exe').exists())
        os.environ['H3_GGUF_OFFLINE']='1'
        self.assertEqual(rt.install(self.folder,True,self.report),exe)
        self.assertEqual(self.fetch.call_count,3)
        self.assertEqual(self.check.call_count,2)

    def test_cpu(self):
        self.assertTrue(rt.install(self.folder,False,self.report).exists())
        self.assertEqual(self.fetch.call_count,2)

    def test_bad_checksum(self):
        self.info['assets'][1]['digest']='sha256:'+'f'*64
        with self.assertRaisesRegex(RuntimeError,'incorrect download'):
            rt.install(self.folder,True,self.report)
        self.check.assert_not_called()
        self.assertEqual(list(self.folder.iterdir()),[])

    def test_bad_url(self):
        for url in ('http://github.com/x','https://example.org/x','https://github.com@evil.invalid/','https://api.github.com:8000'):
            with self.assertRaises(ValueError):
                rt.check_url(url)
        self.info['assets'][0]['browser_download_url']='https://example.org/'
        with self.assertRaisesRegex(RuntimeError,'Missing verified'):
            rt.install(self.folder,True,self.report)
        self.check.assert_not_called()

    def test_no_unsafe_extraction(self):
        for filename in ('../llama-server.exe','c:/foo.dll','/evil.dll','bad\\..\\foo.dll'):
            with self.assertRaises(ValueError):
                rt.unpack(io.BytesIO(archive([filename])),self.folder)

    def test_probe_failure_does_not_install(self):
        self.check.side_effect=RuntimeError('DLLs missing')
        with self.assertRaisesRegex(RuntimeError,'DLLs missing'):
            rt.install(self.folder,True,self.report)
        self.assertEqual(list(self.folder.iterdir()),[])

    def test_dont_unload_forge_on_download_failure(self):
        memory=Mock()
        f=self.folder/'MiniMax-H3'/'writer'/'qwen'
        f.mkdir(parents=True)
        (f/'a.gguf').touch()
        (f/'mmproj.gguf').touch()
        with patch.dict(sys.modules,{'backend':NS(memory_management=memory),'modules':NS(paths_internal=NS(models_path=self.folder))}),patch.object(gguf_writer,'CONFIG',self.folder/'missing'),patch.object(rt,'resolve',side_effect=RuntimeError('download failure')):
            with self.assertRaisesRegex(RuntimeError,'download failure'):
                writer.draft('T2VA',5,'A house','GGUF · a.gguf',[None,None,[],[],[]])
        memory.unload_all_models.assert_not_called()
