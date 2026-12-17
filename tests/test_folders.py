import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
from h3neo_studio import catalog as c, preferences, downloads


class Folders(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.base=self.root/'Stable-diffusion'
        (self.base/'MMH3').mkdir(parents=True)
        self.entries={}
        modules=NS(paths_internal=NS(models_path=self.root),sd_models=NS(checkpoints_list=self.entries),shared=NS(cmd_opts=NS()))
        ctx=patch.dict(sys.modules,{'modules':modules})
        ctx.start()
        self.addCleanup(ctx.stop)

    def model(self,name):
        f=self.base/name
        f.parent.mkdir(exist_ok=True,parents=True)
        f.touch()
        self.entries['Hybrid [123]']=NS(filename=str(f))
        return f

    def test_empty_legacy_folder(self):
        f=self.model('MINIMAX H3/MiniMax H3 [Hybrid] V4 INT8.safetensors')
        for selected in (None,'Hybrid [123]'):
            self.assertEqual(c.location(0,selected),str(f.parent))
        self.assertEqual(downloads.destination(downloads.LABELS[0]).parent,f.parent)
        with patch.object(preferences.sys,'platform','win32'),patch.object(preferences.os,'startfile',create=True) as show:
            preferences.browse(0,'Hybrid [123]')
            show.assert_called_once_with(str(f.parent))

    def test_aliases(self):
        for name in ('MM H3','MMH3','MiniMaxH3','MiniMax H3','mini_max-H3','VIDEO H3','Mini Max H3 2026'):
            self.assertTrue(c.matches(0,'custom',name+'/file.safetensors'))
            self.assertTrue(c.matches(0,name+' Hybrid.safetensors'))
        self.assertFalse(c.matches(0,'other.safetensors'))

    def test_loose_file(self):
        self.model('MiniMax H3 Hybrid.safetensors')
        self.assertEqual(c.location(0),str(self.base))

    def test_selection_wins(self):
        self.model('MMH3/test.safetensors')
        for name in ('Movies/new/custom.safetensors',self.root/'external'/'custom.safetensors'):
            f=self.model(name)
            self.assertEqual(c.location(0,'Hybrid [123]',strict=True),str(f.parent))
        with self.assertRaises(ValueError):
            c.location(0,'../../other',strict=True)

    def test_other_roles(self):
        f=self.model('Other/x.safetensors')
        with patch.dict(sys.modules,{'modules_forge':NS(main_entry=NS(module_list={'key':str(f)})),'networks':NS(available_networks={'key':NS(filename=f)})}):
            for i in (2,3,4,5,6):
                self.assertEqual(c.location(i,'key',strict=True),str(f.parent))
        folder=self.root/'MM H3'/'writer'/'Qwen'
        folder.mkdir(parents=True)
        (folder/'config.json').touch()
        self.assertEqual(c.location(7,'Qwen',strict=True),str(folder))
        latent=self.root/'latent_upscale_models'/'foo'
        latent.mkdir(parents=True)
        (latent/'test.safetensors').touch()
        self.assertEqual(c.location(8,str(Path('foo/test.safetensors')),strict=True),str(latent))
