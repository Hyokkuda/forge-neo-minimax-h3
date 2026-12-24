import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace as NS
import sys
from h3neo_studio import preferences as p, downloads, editor

class TestPreferences(unittest.TestCase):
    def test_3090(self):
        with patch.object(p,'specs',return_value=('3090',24,64)):
            text,choices=p.advice()
            self.assertIn('4B',text)
            self.assertTrue(any('INT4' in s for s in choices))
            self.assertFalse(any('Qwen4' in s for s in choices))
            self.assertEqual(p.advice(True)[1],list(downloads.FILES))
    def test_small_gpu(self):
        with patch.object(p,'specs',return_value=('small',8,16)):
            self.assertFalse(any('4B' in s or 'upscaler' in s for s in p.advice()[1]))
    def test_context(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(p,'CONTEXT',Path(tmp)):
            p.save('FL2VA','Ma scène')
            self.assertEqual(p.read('FL2VA'),'Ma scène')
            self.assertEqual(p.read('I2VA'),p.vision_instructions('I2VA'))
            p.save('FL2VA',editor.instructions('FL2VA'))
            self.assertEqual(p.read('FL2VA'),editor.instructions('FL2VA'))
            with self.assertRaises(ValueError): p.save('../bad','test')
    def test_new_models(self):
        data=NS(raise_for_status=lambda:None,json=lambda:[{'id':'Qwen/Qwen5-VL-4B'},{'id':'x/Qwen5-gguf'}])
        with patch.dict(sys.modules,{'requests':NS(get=lambda *a,**k:data)}):
            self.assertIn('Qwen5-VL',p.discover())
            self.assertNotIn('gguf',p.discover())
    def test_folder(self):
        with patch.dict(sys.modules,{'modules':NS(shared=NS(cmd_opts=NS(listen=True)))}):
            self.assertIn('disabled',p.browse(0))
