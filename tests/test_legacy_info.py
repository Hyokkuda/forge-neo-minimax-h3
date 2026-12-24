"""Regression coverage for the original Forge comment format."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from h3neo_studio import core, legacy, info_panel, video_info

PROMPT = ('integrated_multimodal_description: [Shot 1] <d>[English] Hello, world!</d>\n\n'
          'overall_soundscape: Wind\n\nnon_diegetic_music: N/A')
PARAMS = ('Steps: 8, Sampler: Res Multistep, Schedule type: Simple, CFG scale: 1.0, Seed: 0, '
          'Size: 768x1376, Model: "Example, H3", Model hash: 123abcd, Module 1: SDXL, '
          'H3 Frames: 243, H3 FPS: 24, H3 Audio: True, H3 Output: Video, '
          'Lora hashes: "Turbo: 123, Test: abc", Shift: 12.0, Version: neo-2.34')


class LegacyInfo(unittest.TestCase):
    def test_all_modes(self):
        for mode,flags in [('T2VA',''),('I2VA',', H3 First frame: True'),
                           ('FL2VA',', H3 First frame: True, H3 Last frame: True'),
                           ('L2VA',', H3 Last frame: True'),('REF2VA',', H3 Mode: Ref2VA, H3 References: 2')]:
            with self.subTest(mode=mode):
                data=legacy.parse(PROMPT+'\r\n'+PARAMS+flags,{})
                self.assertEqual(data['studio_mode'],mode)
                self.assertEqual(data['seed'],0)
                self.assertEqual(data['checkpoint'],'Example, H3')
                self.assertEqual(data['target_seconds'],10)
                self.assertNotIn('modules',data)
                self.assertNotIn('fps',data)

    def test_read_only_fallback(self):
        for suffix in ['Steps: 8, Seed: 45','Steps: 10, H3 Frames: 124','Steps: 4, Seed: bad, H3 Frames: 22, H3 FPS: 24']:
            self.assertIsNone(legacy.read({'comment':PROMPT+'\n'+suffix},{}))

    @unittest.skipUnless(shutil.which('ffmpeg'),'requires FFmpeg')
    def test_import_interpolated_clip(self):
        import numpy as np
        from forge_h3.media import export_video
        comment=core.format_prompt('FL2VA',PROMPT,243,True)+' <lora:Turbo:1>\n'+PARAMS+', H3 First frame: True, H3 Last frame: True'
        with tempfile.TemporaryDirectory() as tmp:
            name=Path(tmp)/'example.mp4'
            export_video(np.zeros((12,64,96,3),dtype=np.uint8),None,name,infotext=comment,smooth=True)
            original=name.read_bytes()
            html,text,raw,state=info_panel.present('Video',name,None)
            self.assertEqual(name.read_bytes(),original)
        self.assertEqual(text,PROMPT)
        self.assertIn('48 FPS',html)
        self.assertIn('Generated FPS',html)
        self.assertIn('Turbo',html)
        data=json.loads(raw)
        self.assertEqual(data['original_tags']['comment'],comment)
        self.assertEqual((data['native_frames'],data['frames']),(243,23))
        self.assertEqual((data['width'],data['height']),(96,64))
        self.assertEqual(state['seed'],'0')
        self.assertTrue(state['smooth'])
        self.assertEqual(state['studio_mode'],'FL2VA')
        self.assertEqual(state['prompt'],PROMPT)
