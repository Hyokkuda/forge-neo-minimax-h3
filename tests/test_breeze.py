"""No model downloads. Exercise real files, FFmpeg and a stand-in CLI."""
import os
import shutil
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch

import numpy as np
from h3neo_studio import breeze, runtime


class Voice(unittest.TestCase):
    def setUp(self):
        self.mm = Mock()
        modules = {'modules': NS(shared=NS(opts=NS())),
                   'gradio': NS(update=lambda: 'skip'),
                   'backend': NS(memory_management=self.mm)}
        p = patch.dict(sys.modules, modules)
        p.start()
        self.addCleanup(p.stop)
        self.clip = (32000, np.ones(64000, dtype=np.int16))

    def test_empty(self):
        with patch.object(runtime, 'job') as job:
            self.assertIsNone(breeze.make_voice('a.wav','','line','')[0])
            job.assert_not_called()

    def test_model_selection(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(breeze,'base',return_value=Path(folder)/'Forge-Neo/models'):
            root=Path(folder)/'ComfyUI/models/breezetts2'/breeze.REPO.replace('/', '_')
            (root/'audio_tokenizer').mkdir(parents=True)
            self.assertIsNone(breeze.locate(breeze.AUTO))
            for key in breeze.COMMON:
                (root/key).touch()
            (root/breeze.weight('INT8 hybrid')).touch()
            self.assertEqual(breeze.locate(breeze.AUTO)[2], 'INT8 hybrid')
            self.assertIsNone(breeze.locate('BF16'))
            with patch.object(breeze,'launch') as worker:
                self.assertIn('Ready',list(breeze.download(breeze.AUTO))[-1])
                worker.assert_called_once()
            (root/breeze.weight('BF16')).touch()
            self.assertEqual(breeze.locate(breeze.AUTO)[2], 'BF16')

    def test_download(self):
        def fetch(**kw):
            self.assertEqual(kw['repo_id'],breeze.REPO)
            self.assertIn(breeze.weight('BF16'), kw['allow_patterns'])
            self.assertNotIn(breeze.weight('INT8 hybrid'), kw['allow_patterns'])
            for name in (*breeze.COMMON,breeze.weight('BF16')):
                target=Path(kw['local_dir'])/name
                target.parent.mkdir(exist_ok=True,parents=True)
                target.touch()
        with tempfile.TemporaryDirectory() as tmp, patch.object(breeze,'base',return_value=Path(tmp)/'Forge/models'), patch.dict(sys.modules,{'huggingface_hub':NS(snapshot_download=fetch)}),patch.object(breeze,'launch'):
            self.assertIn('Ready',list(breeze.download(breeze.AUTO))[-1])
            self.assertEqual(breeze.locate('BF16')[0],breeze.destination())

    def test_worker_error(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(breeze,'RUNNER',Path(folder)/'mock.py'):
            breeze.RUNNER.write_text("raise RuntimeError('test failure')")
            with self.assertRaisesRegex(ValueError,'test failure'):
                breeze.launch(Path(folder),'check')

    def test_slot(self):
        a,b,c,note = breeze.send(self.clip,*([None]*15))
        self.assertIs(a,self.clip)
        self.assertEqual((b,c),('skip','skip'))
        self.assertIn('<Audio 1>',note)

    def test_limit(self):
        for refs in [['img']*12+[None]*3, [None]*12+['a','b','c'], [None]*14+['c']]:
            self.assertEqual(breeze.send(self.clip,*refs)[:3], ('skip',)*3)
        clip = (32000,np.ones(480001))
        self.assertIn('15 s',breeze.send(clip,*([None]*15))[-1])

    @unittest.skipUnless(shutil.which('ffmpeg'),'FFmpeg')
    def test_cli_and_slot(self):
        with tempfile.TemporaryDirectory(prefix='voice test ') as tmp:
            home=Path(tmp)
            self.mm.get_torch_device.return_value=NS(type='cuda',index=0)
            worker=home/'voice worker.py'
            worker.write_text("""
import json, shutil, os, sys
assert sys.flags.isolated and os.environ['HF_HUB_OFFLINE']=='1'
data=json.load(open('request.json'))
assert data['transcript']=='Hello!' and data['line']=='你好 & bye' and data['instruction']=='softly'
assert data['gpu']==0 and data['weights']=='test.safetensors'
shutil.copy('source.wav','preview.wav')
""", encoding='utf-8')
            def sample(n):
                file=home/f'voice {n}.wav'
                with wave.open(str(file),'wb') as w:
                    w.setparams((1,2,24000,0,'NONE',''))
                    w.writeframes((np.sin(np.arange(n*24000)*0.1)*10000).astype('<i2').tobytes())
                return str(file)
            with patch.object(breeze,'RUNNER',worker):
                clip,note=breeze.synthesize(sample(1),'Hello!','你好 & bye','softly',shutil.which('ffmpeg'), (home,'test.safetensors','BF16'))
            self.assertEqual(len(clip[1]),64000)
            self.assertTrue(clip[1][:31000].any())
            self.assertFalse(clip[1][33000:].any())
            self.mm.unload_all_models.assert_called_once()
            a,b,c,note=breeze.send(clip,*([None]*12+[sample(13),None,None]))
            self.assertIs(b,clip)
            self.assertEqual((a,c),('skip','skip'))
            self.assertIn('<Audio 2>',note)
            self.assertIn('15 s',breeze.send(clip,*([None]*12+[sample(14),None,None]))[-1])

    def test_manual_target(self):
        for i in range(3):
            sent=breeze.target_slot(i+1)(self.clip,*([None]*15))
            self.assertIs(sent[i],self.clip)
            self.assertIn('Fill' if i else '<Audio 1>',sent[-1])
        refs=[None]*15
        refs[-2]='existing'
        result=breeze.target_slot(2)(self.clip,*refs)
        self.assertIn('occupied',result[-1])
        self.assertEqual(result[:3],('skip',)*3)
        self.assertIn('12 reference',breeze.target_slot(3)(self.clip,*(['img']*12+[None]*3))[-1])

    def test_preference(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(breeze,'PREFERENCE',Path(tmp)/'voice.json'):
            self.assertEqual(breeze.preferred(),breeze.AUTO)
            breeze.remember_voice('INT8 hybrid')
            self.assertEqual(breeze.preferred(),'INT8 hybrid')
            breeze.remember_voice('invalid')
            self.assertEqual(breeze.preferred(),'INT8 hybrid')
            breeze.remember_voice(breeze.AUTO)
            self.assertEqual(breeze.preferred(),breeze.AUTO)

    def test_download_preview(self):
        import base64, io
        link=breeze.wav_link(self.clip)
        data=base64.b64decode(link.split('base64,')[1].split('"')[0])
        with wave.open(io.BytesIO(data),'rb') as wav:
            self.assertEqual(wav.getframerate(),32000)
            self.assertEqual(wav.readframes(64000),self.clip[1].tobytes())
        self.assertNotIn('href',breeze.wav_link(None))

    def test_required_transcript(self):
        audio, clip, message = breeze.make_voice("sample.wav", "  ", "Hello", "")
        self.assertIsNone(audio)
        self.assertIsNone(clip)
        self.assertIn("required", message)
        self.assertIn("Sound examples", message)

    def test_cue_punctuation(self):
        import re
        tags = re.findall(r'data-h3cue="([^"]+)"', breeze.cue_buttons())
        self.assertEqual(len(tags), len(set(tags)))
        self.assertEqual({t for t in tags if not t.isascii()}, {'[笑]', '[叹气]', '[咳嗽]', '[清嗓子]'})
        self.assertTrue(all(t.startswith('(') and t.endswith(')') for t in tags if t.isascii()))
        self.assertTrue({'(laugh)', '(sigh)', '(clears throat)', '(cough)', '(chuckle)', '(whisper)'} <= set(tags))
