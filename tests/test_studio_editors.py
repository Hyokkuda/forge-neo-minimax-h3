import unittest
from unittest.mock import patch
from h3neo_studio import editor,core,catalog
from h3neo_studio.meter import Meter

class TestStudioEditors(unittest.TestCase):
    def test_all_modes(self):
        for mode in core.MODES:
            fields=['<Picture 1>','[reference generation]','fully_preserved','A wave.\n[Shot 2] At 00:02.100, cut to shore.','Surf','N/A']
            text=editor.compose(mode,fields)
            result=core.format_prompt(mode,text,124,True)
            self.assertEqual(editor.compose(mode,editor.parse(result)),text)
            if mode in ('L2VA','FL2VA'):
                self.assertIn('Shot 2',result.splitlines()[0])
                self.assertIn('5.17',result.splitlines()[0])
            if mode=='REF2VA':
                self.assertEqual(editor.fields(mode),tuple(line.split(':')[0] for line in text.split('\n\n')))
    def test_incomplete(self):
        parts=editor.parse('A fox runs.')
        self.assertIn('[Shot 1] A fox runs.',editor.compose('T2VA',parts))
        self.assertIn('non_diegetic_music: N/A',editor.compose('T2VA',parts))
        self.assertRaises(ValueError,editor.compose,'REF2VA',parts)
        self.assertEqual(core.format_prompt('T2VA','Plain text',124,False),'Plain text')
    def test_library(self):
        noise=['LoRA '+str(n) for n in range(1500)]
        items=['MMH3 FL2VA','minimax_h3_ref2v_turbo','custom','private']+noise
        paths={(5,'custom'):r'C:\models\Lora\MMH3\custom.safetensors'}
        saved=[None]*9
        saved[5]='private'
        groups=catalog.filtered([items]*9,paths,saved)
        self.assertEqual(groups[5],['MMH3 FL2VA','custom','private'])
        self.assertEqual(groups[6],['minimax_h3_ref2v_turbo'])
        self.assertEqual(groups[0],['MMH3 FL2VA'])
        self.assertEqual(catalog.filtered([items]*9,paths,saved,True)[0],items)
    def test_progress(self):
        m=Meter()
        with patch('h3neo_studio.meter.time.monotonic',side_effect=[0,2,8,8,10,12,13,14]):
            m.start(8)
            m.mark('DiT pass 1 entered')
            m.mark('Pass 1 | completed block 50/50 | CUDA free 3000 MiB')
            self.assertIn('Stage ETA ~0:42',m.display())
            m.mark('Refine tile 2/8 | completed block 50/50')
            self.assertIn('25%',m.display())
            m.finish(True)
            self.assertIn('Completed',m.display())
    def test_writer(self):
        for mode in core.MODES:
            for field in editor.fields(mode):
                self.assertIn(field,editor.instructions(mode))
