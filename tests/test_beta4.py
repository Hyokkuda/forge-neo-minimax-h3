"""Regression checks for single exports, profile moves and Video Info."""
import json
from pathlib import Path
import tempfile
import shutil
import unittest
from unittest.mock import patch

from h3neo_studio import storage, core, catalog, info_panel, video_info


class Upgrade(unittest.TestCase):
    def test_import_once_then_replace_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            app=Path(tmp)/'Forge Neo'
            root=app/'extensions'/'forge-neo-minimax-h3'
            root.mkdir(parents=True)
            for name in ['models.local.json','gguf.local.json','breeze.local.json',
                         'writer-context/FL2VA.txt','writer-presets/abc.json']:
                old=root/name
                old.parent.mkdir(exist_ok=True)
                old.write_text('saved',encoding='utf8')
                new=storage.private(name,root)
                self.assertEqual(new,app/'minimax-h3'/name)
                self.assertEqual(old.read_bytes(),new.read_bytes())
                new.write_text('newer',encoding='utf8')
                self.assertEqual(storage.private(name,root).read_text(),'newer')
            shutil.rmtree(root)
            root.mkdir()
            self.assertEqual(storage.private('models.local.json',root).read_text(),'newer')
            self.assertEqual(storage.private('models.local.json',root.with_name('renamed')).read_text(),'newer')

    def test_filtered_inventory_and_titles(self):
        model='Artist/sub/model.safetensors [b8765432]'
        saved=[r'Artist\sub\Model.safetensors [abcdef01]']+[None]*8
        filtered=catalog.filtered([[model]]+[[]]*8,{},saved)
        self.assertEqual(core.choices(filtered,saved)[0][1],model)
        self.assertEqual(storage.resolve_name('old/weight.bin',['other/weight.bin']),'other/weight.bin')
        self.assertIsNone(storage.resolve_name('old/weight.bin',['a/weight.bin','b/weight.bin']))
        self.assertIsNone(core.choices([['MiniMax FL2VA']]+[[]]*8,saved)[0][1])


class VideoPanel(unittest.TestCase):
    def test_markup_and_send(self):
        raw=dict(schema=video_info.SCHEMA,studio_mode='FL2VA',seed=0,checkpoint='<img onerror="bad">',
                 sampler='Euler',fps=48,steps=9,short_edge=768,sharpen=False,include_audio=True,
                 render_prompt='<lora:example:1>',modules=['writer','video','audio'])
        body='integrated_multimodal_description: <d>Hi</d> <script>test</script>\noverall_soundscape: Wind\nnon_diegetic_music: N/A'
        with patch.object(video_info,'inspect_video',return_value=('H3',body,json.dumps(raw))):
            panel,prompt,_,state=info_panel.present('Video','clip.mp4',None)
        self.assertIn('Overall soundscape',panel)
        self.assertIn('&lt;lora:example:1&gt;',panel)
        self.assertIn('&lt;d&gt;',panel)
        self.assertNotIn('<script>',panel)
        self.assertNotIn('<img',panel)
        self.assertEqual(state['seed'],'0')
        self.assertTrue(state['smooth'])
        self.assertEqual(state['short_edge'],'768')
        self.assertNotIn('modules',state)
        self.assertNotIn('checkpoint',state)
        self.assertEqual(state['prompt'],body)

    def test_foreign_clip_empty_or_invalid(self):
        with patch.object(video_info,'inspect_video',return_value=('Other','comment','{"seed":2}')):
            self.assertFalse(info_panel.present('Video','foo.mp4',None)[-1])
        self.assertFalse(info_panel.present('Video',None,None)[-1])
        self.assertEqual(info_panel.transferable('ok',dict(seed=True,steps=900,target_seconds=-3,
                          sampler=['x'],short_edge=144,studio_mode='other',h264_crf=99)),{'prompt':'ok'})

    def test_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'legacy.json'
            source.write_text(json.dumps(dict(prompt='Hello',seed=45)),encoding='utf8')
            state=info_panel.present('Legacy JSON',None,source)[-1]
            self.assertEqual(state,dict(prompt='Hello',seed='45'))
