import unittest
from unittest.mock import patch
from types import SimpleNamespace as NS
from h3neo_studio import visual

class Visual(unittest.TestCase):
    def test_slots(self):
        data=['opening','last','a','b']+[None]*7+['video',None,None,'audio',None,None]
        self.assertEqual(visual.slots('REF2VA',data),(None,None,['a','b'],['video'],['audio']))
        self.assertEqual(visual.slots('FL2VA',data),('opening','last',[],[],[]))
        data[2]=None
        with self.assertRaisesRegex(ValueError,'Picture 1'):
            visual.slots('REF2VA',data)
        with self.assertRaisesRegex(ValueError,'12'):
            visual.slots('REF2VA',['a']*17)
    def test_adapters(self):
        a,b=NS(filename='a'),NS(filename='b')
        with patch.object(visual,'registry',return_value=({'a':a,'b':b},{'alias':a})):
            self.assertEqual(visual.tags('<lora:alias:0.5>\n<lora:b:-1>',None,''),'<lora:alias:0.5> <lora:b:-1>')
            for tag in ['<lora:alias:1>','<lora:z:1>','<lora:b:nan>','bad']:
                with self.assertRaises(ValueError):
                    visual.tags(tag,'a','')
            self.assertIn('data-h3-name="a"',visual.cards('LoRA','',True,1)[0])
