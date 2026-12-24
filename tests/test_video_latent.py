import unittest
import tempfile
from pathlib import Path
import numpy as np
from h3neo_studio import latent

class Array(np.ndarray):
    def contiguous(self):
        return self.copy()
    def new_empty(self,shape):
        return np.empty(shape,self.dtype).view(Array)

def fake(video,h,w,path):
    return video.repeat(2,-2).repeat(2,-1)

class VideoUpscale(unittest.TestCase):
    def test_time_order(self):
        for length in (2,16,17,37,72,107):
            source=np.arange(24*length*6).reshape(1,24,length,3,2).view(Array)
            for chunk in (False,True):
                out=latent.enlarge(source,'test',chunk,fake,lambda:False)
                self.assertEqual(out.shape,(1,24,length,6,4))
                np.testing.assert_array_equal(out[:,:, :,::2,::2],source)
    def test_memory_mode(self):
        for total in range(1,108):
            blocks=list(latent.windows(total,True))
            self.assertEqual([x for a,b,i,j in blocks for x in range(i,j)],list(range(total)))
            self.assertTrue(all(0<=a<=i<j<=b<=total and b-a<=16 for a,b,i,j in blocks))
    def test_interrupted(self):
        with self.assertRaises(InterruptedError):
            latent.enlarge(np.empty((1,24,37,3,2)),'test',True,fake,lambda:True)
    def test_shape_guard(self):
        with self.assertRaises(ValueError):
            latent.enlarge(np.empty((1,24,37,3,2)).view(Array),'test',False,lambda *x:x[0],lambda:False)
    def test_nested_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'MMH3'/'MiniMax H3 - Latent Upscaler 3D - BF16.safetensors'
            p.parent.mkdir()
            p.touch()
            self.assertEqual(list(latent.catalog(Path(tmp)).values()),[p])
            self.assertIsNone(latent.resolve('(off)'))
