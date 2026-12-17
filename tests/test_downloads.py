import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from h3neo_studio import downloads as d

class Response(io.BytesIO):
    status=200

class DownloadTests(unittest.TestCase):
    def setUp(self):
        d.stop.clear()
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.part=self.root/'model.part'
        self.data=b'0123456789'
        self.digest=hashlib.sha256(self.data).hexdigest()

    def test_resume(self):
        self.part.write_bytes(self.data[:4])
        response=Response(self.data[4:])
        response.status=206
        response.headers={'Content-Range':'bytes 4-9/10'}
        with patch('urllib.request.urlopen',return_value=response) as get:
            d.transfer('https://example.org',self.part,10,self.digest,lambda *_:None)
            self.assertEqual(get.call_args.args[0].get_header('Range'),'bytes=4-')
        self.assertEqual(self.part.read_bytes(),self.data)

    def test_ignored_range_and_bad_hash(self):
        self.part.write_bytes(b'old')
        with patch('urllib.request.urlopen',return_value=Response(self.data)):
            with self.assertRaises(ValueError):
                d.transfer('https://example.org',self.part,10,'f'*64,lambda *_:None)
        self.assertFalse(self.part.exists())

    def test_install_both_kinds(self):
        for label in [d.LABELS[0],'Vision writer · Qwen3-VL 2B Instruct','Vision writer · Qwen3-VL 4B Instruct']:
            file=d.FILES[label][2]
            items=[(file or 'model.safetensors',10,self.digest)]
            if not file:
                items.append(('config.json',10,hashlib.sha1(b'blob 10\0'+self.data).hexdigest()))
            with patch.object(d.catalog,'location',return_value=str(self.root)),patch.object(d,'manifest',return_value=('a'*40,items)),patch('urllib.request.urlopen',side_effect=lambda *a,**k:Response(self.data)):
                d.install(label,lambda _:None)
                path=d.destination(label)
                self.assertEqual((path if file else path/'config.json').read_bytes(),self.data)
                with self.assertRaises(FileExistsError):
                    d.install(label,lambda _:None)

    def test_no_arbitrary_url(self):
        self.assertEqual(d.start('https://example.org'),'Choose a model first.')
        self.assertEqual(len(d.FILES),19)
