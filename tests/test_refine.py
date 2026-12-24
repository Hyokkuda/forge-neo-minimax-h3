import unittest
import numpy as np
from h3neo_studio.refine import frames, geometry, combine, windows


class Refinement(unittest.TestCase):
    def test_recorded_layout(self):
        length,tiles=geometry(144,96,24)
        self.assertEqual(list(windows(37,length)),[(0,30),(25,37)])
        self.assertEqual([tuple(x*16 for x in t) for t in tiles],
                         [(0,0,832,1216),(704,0,1536,1216),(0,1088,832,2304),(704,1088,1536,2304)])
        self.assertEqual([frames(k) for k in (0,25,30,37)],[0,85,102,124])

    def test_shared_noise_and_temporal_anchor(self):
        data=np.ones((1,1,37,8,8),np.float32)
        audio=np.zeros((1,1,207),np.float32)
        noise=data*5
        keys=[(0,data[:,:,:1]),(123,data[:,:,:1]*8)]
        calls=[]
        def predict(x,sound,k,start,end,rect):
            calls.append((sound.shape[-1],len(k)))
            np.testing.assert_allclose(x,4)
            if start:
                self.assertEqual(k[1][0],38)
                np.testing.assert_allclose(k[0][1],1)
            return np.full_like(x,0 if start else 4)
        out=combine(data,noise,audio,keys,30,[(0,0,6,8),(2,0,8,8)],predict)
        self.assertEqual(calls,[(170,1)]*2+[(65,2)]*2)
        np.testing.assert_allclose(out[0,0,24:31,3,4],[1,1.5,2,2.5,3,3.5,4],rtol=1e-6)
        np.testing.assert_allclose(data,1)

    def test_coverage(self):
        for gib in [12,16,24]:
            for h,w in [(64,96),(96,64),(144,96),(96,144),(48,48),(44,112),(192,192)]:
                length,tiles=geometry(h,w,gib)
                mask=np.zeros((h,w))
                for x,y,r,b in tiles:
                    self.assertFalse((x|y|r|b)%2)
                    mask[y:b,x:r]=1
                self.assertTrue(mask.all())
                for total in range(7,108,5):
                    ranges=list(windows(total,length))
                    self.assertEqual(ranges[-1][1],total)
                    for prev,cur in zip(ranges,ranges[1:]):
                        self.assertEqual(prev[1]-cur[0],5)
