import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from types import SimpleNamespace as NS
import unittest
import sys
from unittest.mock import patch, MagicMock

import numpy as np
from forge_h3.media import export_video
from h3neo_studio import __version__, video_info as vi



class VideoInfo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root/'test video.mp4'
        self.info = dict(schema=vi.SCHEMA, version=__version__, prompt='Hello', studio_mode='REF2VA', seed=42)

    def test_generation_settings(self):
        p = NS(studio_embed=True, studio_mode='FL2VA', studio_prompt='user', studio_render_prompt='formatted',
               studio_format=True, studio_seconds=5, studio_short=512, studio_aspect='Auto', steps=8,
               sampler_name='Euler', scheduler='Simple', cfg_scale=1, distilled_cfg_scale=12,
               studio_checkpoint=NS(filename=r'C:\private\sample.safetensors'), studio_modules=['/private/encoder'],
               studio_sparse=None, studio_reserve=True, studio_report={'seed':123}, unrelated='private')
        req = NS(width=512, height=768, first_frame=True, last_frame=True, audio_shift=3,
                 references=0, reference_videos=0, reference_audios=0)
        gen = NS(seed=123, studio_latent=('/private/up.safetensors', True))
        data = vi.generation_info(p,req,gen,None)
        self.assertNotIn('private', json.dumps(data))
        self.assertEqual(data['latent_upscaler'],'up.safetensors')
        self.assertEqual(data['checkpoint'],'sample.safetensors')
        self.assertEqual(data['enhanced_refinement'],{'seed':123})
        self.assertEqual(data['prompt'],'user')
        p.studio_embed=False
        self.assertIsNone(vi.generation_info(p,req,gen,None))

    @unittest.skipUnless(shutil.which('ffmpeg'),'requires FFmpeg')
    def test_forge_export_paths(self):
        from forge_h3 import integration
        frames=MagicMock()
        frames.clamp().mul().round().to().permute().contiguous().numpy.return_value = np.zeros((12,64,96,3), np.uint8)
        gen=NS(seed=42, frames=frames, waveform=None)
        req=NS(include_audio=False)
        p=NS(studio_mode="T2VA",h3_controls=[NS(preprocessor=True,frames=frames)],studio_smooth=True,studio_sharpen=True,studio_crf=10,outpath_samples=self.root,
             h3_upscale={"upscaler":"Lanczos","scale":2})
        shared=NS(opts=NS(), state=NS(interrupted=False))
        resize=lambda x: x.repeat(2,axis=0).repeat(2,axis=1)
        with patch.dict(sys.modules,{"modules":NS(shared=shared),"torch":NS(uint8=None)}), \
             patch.object(vi,'generation_info',return_value=self.info), \
             patch.object(integration.upscale_module,'free_vram'), \
             patch.object(integration.upscale_module,'frame_function',return_value=resize):
            result=NS(comments="")
            integration._write_video(p,result,req,gen)
        self.assertEqual(len(list(self.root.iterdir())),1)
        self.assertTrue(str(result.video_path).endswith('-upscaled-48fps-sharp.mp4'))
        sizes={json.loads(vi.inspect_video(file)[2])['width'] for file in self.root.glob('*.mp4')}
        self.assertEqual(sizes,{192})
        self.assertIn('Lanczos',vi.inspect_video(result.video_path)[2])

    def test_legacy_file_and_clear(self):
        legacy = self.source.with_suffix('.json')
        legacy.write_text(json.dumps(dict(prompt='old prompt',seed=0)),encoding='utf-8')
        self.assertEqual(vi.inspect_video(legacy)[1],'old prompt')
        self.assertEqual(vi.inspect_video(None)[1:],('',''))
        legacy.write_bytes(b'[' * 3000)
        self.assertIn('Could not read',vi.inspect_video(legacy)[0])
        legacy.write_bytes(b' '*(vi.LIMIT+1))
        self.assertIn('Could not read',vi.inspect_video(legacy)[0])

    def test_malformed_unsupported(self):
        for raw in (b'',b'not a video',b'\x00\x00\x00\x01moov'+b'\xff'*8):
            self.source.write_bytes(raw)
            self.assertIn('Could not read',vi.inspect_video(self.source)[0])

    def render(self, embed=True, audio=False, **kw):
        frames = np.full((12,64,96,3),60,dtype=np.uint8)
        sound = np.zeros((2,16000),dtype=np.float32) if audio else None
        return export_video(frames,sound,self.source,crf=14,metadata=self.info if embed else None,**kw)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'requires FFmpeg')
    def test_both_rates_preserve_long_multilingual_text_and_audio(self):
        self.info['prompt']='日本語 <d>[French] Ça va? #1 ; = \\ </d>\n'+'long '*9000
        for rate, expected in [(24,12),(48,23)]:
            path=self.render(audio=True,smooth=rate==48,sharpen=rate==48)
            summary,prompt,raw = vi.inspect_video(path)
            self.assertEqual(prompt,self.info['prompt'])
            self.assertIn('Seed 42',summary)
            probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json',
                '-show_format','-show_streams',path]))
            self.assertEqual(len(probe['streams']),2)
            self.assertEqual(int(probe['streams'][0]['nb_frames']),expected)
            self.assertEqual(probe['streams'][0]['r_frame_rate'],f'{rate}/1')
            self.assertAlmostEqual(float(probe['streams'][1]['duration']),.5,delta=.01)
            meta=json.loads(raw)
            self.assertEqual((meta['fps'],meta['frames'],meta['h264_crf']),(rate,expected,14))
            self.assertEqual(json.loads(probe['format']['tags']['comment'])['prompt'],prompt)
        self.assertEqual(len(list(self.root.iterdir())),1)

    @unittest.skipUnless(shutil.which('ffmpeg'),'requires FFmpeg')
    def test_upscaled_sharp_and_silent(self):
        for sharp in (False,True):
            name=self.render(transform=lambda frame:frame.repeat(2,0).repeat(2,1),sharpen=sharp)
            _,_,details=vi.inspect_video(name)
            meta=json.loads(details)
            self.assertEqual((meta['width'],meta['height'],meta['fps']),(192,128,24))
            self.assertFalse(meta['include_audio'])
        self.assertTrue(meta['sharpen'])
        self.assertFalse(list(self.root.glob('*.json')))

    @unittest.skipUnless(shutil.which('ffmpeg'),'requires FFmpeg')
    def test_privacy_ignores_stale_sidecars(self):
        stale=self.source.with_suffix('.json')
        stale.write_text('SECRET')
        for smooth in (False,True):
            name=self.render(False,audio=True,smooth=smooth)
            self.assertEqual(vi.mp4_tags(name),{})
            self.assertIn('No embedded',vi.inspect_video(name)[0])
        self.assertEqual(stale.read_text(),'SECRET')
        self.assertEqual(len(list(self.root.glob('*.json'))),1)

    @unittest.skipUnless(shutil.which('ffmpeg'),'requires FFmpeg')
    def test_legacy_comment_and_mdta(self):
        original=self.render(False,infotext='Old Forge · Seed 7')
        self.assertEqual(vi.inspect_video(original)[1],'Old Forge · Seed 7')
        copy=self.root/'metadata.mp4'
        subprocess.run(['ffmpeg','-v','error','-i',original,'-c','copy','-map_metadata','-1',
                        '-movflags','use_metadata_tags','-metadata','workflow={"nodes":[]}',
                        '-metadata','prompt=hello',str(copy)],check=True)
        _,prompt,details=vi.inspect_video(copy)
        self.assertEqual(prompt,'hello')
        self.assertIn('workflow',details)


if __name__=='__main__':
    unittest.main()
