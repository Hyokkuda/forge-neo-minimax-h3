import unittest
from types import SimpleNamespace
from pathlib import Path
from h3neo_studio.output import folder,filters

class OutputTest(unittest.TestCase):
    def test_destination(self):
        opts=SimpleNamespace()
        self.assertEqual(folder(opts,'root'),Path('root/outputs/videos').resolve())
        opts.outdir_videos='output/videos'
        self.assertEqual(folder(opts,'root'),Path('output/videos').resolve())
        opts.outdir_samples='custom'
        self.assertEqual(folder(opts,'root'),Path('custom').resolve())

    def test_original_only(self):
        self.assertEqual(filters(124,False,False),'')
