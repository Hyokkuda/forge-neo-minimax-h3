import io
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import numpy as np
from PIL import Image
from h3neo_studio import preview as p


class Array(np.ndarray):
    def detach(self):return self
    def cpu(self):return self
    def float(self):return self
    def numpy(self):return np.asarray(self)


class MotionTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.job=p.Motion('user',NS(h3_motion_size=320,h3_motion_file=True,h3_motion_frames=3,h3_motion_interval=2),self.root,self.root)
        self.addCleanup(self.job.close)

    def test_loop_and_isolation(self):
        fmt=NS(latent_rgb_factors=np.ones((24,3))/24,latent_rgb_factors_bias=[0]*3)
        x=np.broadcast_to(np.linspace(-.8,.8,7)[None,None,:,None,None],(1,24,7,4,6)).view(Array)
        v=np.full_like(x,.2)
        with patch.dict(sys.modules,{'forge_h3.native.model':NS(MiniMaxH3Latent=lambda:fmt),'gradio':NS(update=lambda:'skip')}):
            self.job.capture(x,v,np.array([500]),1)
            self.assertTrue(self.job.busy.acquire(timeout=5))
            self.job.busy.release()
            with Image.open(self.job.file) as im:
                self.assertEqual(im.n_frames,3)
                self.assertEqual(im.width,320)
                im.seek(1)
                self.assertAlmostEqual(im.convert('RGB').getpixel((1,1))[0],115,delta=5)
            self.assertEqual(p.poll('other',None)[1],'')
            self.assertIn('data:image/webp',p.poll('user',None)[1])
            self.assertEqual(p.poll('user',1)[1],'skip')
            self.job.capture(x,v,np.array([500]),3)
            self.assertEqual(self.job.version,1)
            self.job.close()
            self.job.publish(b'late',4,'RGB')
            self.assertFalse(self.job.file.exists())

    def test_still(self):
        data=p.encode([np.zeros((8,4,3),np.uint8)],128,8,80)
        self.assertEqual(Image.open(io.BytesIO(data)).size,(64,128))

    def test_tiny_selection(self):
        path=self.root/'VAE-taesd'/'MMH3'/'MiniMax H3 - TAE3.safetensors'
        path.parent.mkdir(parents=True)
        path.touch()
        job=p.Motion('tiny',NS(h3_motion_decoder=p.TINY),self.root,self.root)
        self.addCleanup(job.close)
        self.assertEqual(job.path,path)
        self.assertIsNone(job.file)
