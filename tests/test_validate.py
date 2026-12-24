import unittest, tempfile, struct, json
from pathlib import Path
from contextlib import nullcontext
from h3neo_studio.validate import validate, check_size


class Checks(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'test [INT4].safetensors'
        h=json.dumps(dict(x=dict(dtype='U8',shape=[4],data_offsets=[0,4]))).encode()
        h+=b' '*(-len(h)%8)
        self.payload=struct.pack('<Q',len(h))+h+b'1234'

    def test_short(self):
        self.path.write_bytes(self.payload[:-1])
        with self.assertRaisesRegex(ValueError,'1 missing'):
            check_size(self.path)

    def test_long(self):
        self.path.write_bytes(self.payload+b'junk')
        with self.assertRaisesRegex(ValueError,'4 extra'):
            check_size(self.path)

    def test_native_failure(self):
        self.path.write_bytes(self.payload)
        self.assertEqual(check_size(self.path),len(self.payload))
        def fail(*args,**kwargs):
            raise ValueError('native parser rejected')
        with self.assertRaisesRegex(ValueError,'Video VAE'):
            validate([('Video VAE',self.path)],fail)
