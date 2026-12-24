import unittest
import numpy as np
from forge_h3.native.low_memory import add_projection

class Array(np.ndarray):
    def numel(self): return self.size
    def element_size(self): return self.itemsize
    def mul_(self, scale): self *= scale
    def add_(self, value): self += value
    def to(self, dtype): return self.astype(dtype)

class ProjectionTest(unittest.TestCase):
    def test_full_and_partial(self):
        for batch in ((), (2,)):
            for row in (None, 2):
                low = np.ones(batch+(13,3),dtype=np.float32).view(Array)
                up = np.arange(12,dtype=np.float32).reshape(4,3)
                out = np.ones(batch+(13,4+(row or 0)),dtype=np.float32).view(Array)
                expected = out.copy()
                expected[...,row:] += (low @ up.T) * .25
                sizes = []
                def linear(x,w):
                    y = x @ w.T
                    sizes.append(y.nbytes)
                    return y
                add_projection(out, low, up, .25, row, linear, 64)
                self.assertLessEqual(max(sizes),64)
                self.assertGreater(len(sizes),1)
                np.testing.assert_array_equal(out,expected)

class FeedTest(unittest.TestCase):
    def test_chunks(self):
        from forge_h3.native.low_memory import feed_forward_inplace
        class Buffer(Array):
            def copy_(self, value): self[:] = value
        x = np.arange(36183*2).reshape(-1,2).view(Buffer)
        expected = x * 3
        calls = []
        def mlp(part):
            calls.append(len(part))
            return part * 3
        self.assertIs(feed_forward_inplace(x, mlp), x)
        self.assertEqual(calls,[12288,12288,11607])
        np.testing.assert_array_equal(x,expected)
