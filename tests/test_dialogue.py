import unittest
from h3neo_studio import dialogue as d, editor

class Speech(unittest.TestCase):
    def parse(self,text):
        return d.plan(text,'',lambda *args:self.fail(str(args)))

    def test_aubera(self):
        lines=self.parse('Aubera is holding the 4-star dragon ball in her hand while taunting the viewer with a flirtatious line "Are you looking for this?" There should be pink smoke.')
        result=d.enforce('integrated_multimodal_description: [Shot 1] Aubera smirks.\n\noverall_soundscape: Wind.\n\nnon_diegetic_music: N/A',lines)
        self.assertIn('<d>[English] Are you looking for this?</d>',result)
        self.assertIn('Wind.',result)
        self.assertEqual(editor.parse(result)[5],'N/A')

    def test_multilingual(self):
        for text,lang in [('The guy stops and says "Je veux une baguette."','French'),
                          ('彼女は言う「こんにちは！」','Japanese'),('她说：“我爱你。”','Chinese'),
                          ('Elle dit « Are you looking for this? »','English')]:
            self.assertEqual(self.parse(text)[0].language,lang)

    def test_translate(self):
        for text,override in [('Make her say "I love you so much" in Spanish',''),
                              ('Make her say in Spanish "I love you so much"',''),
                              ('Make her say "I love you so much"','Spanish')]:
            lines=d.plan(text,override,lambda *a:'Te quiero mucho.')
            self.assertEqual(lines[0].tag(),'<d>[Spanish] Te quiero mucho.</d>')

    def test_visual(self):
        self.assertFalse(self.parse('A sign reads "Hello".'))
        self.assertFalse(self.parse('The camera moves slowly.'))

    def test_wrong_language(self):
        lines=self.parse('She says "Are you looking for this?"')
        self.assertEqual(d.enforce('integrated_multimodal_description: [Shot 1] She says <d>[Japanese] あれ？</d>',lines).count(lines[0].tag()),1)

    def test_multi(self):
        lines=self.parse('She says "Hello." He replies "Bonjour."')
        self.assertEqual([x.language for x in lines],['English','French'])
        self.assertRaises(ValueError,d.enforce,'[Shot 1] They smile.',lines)

    def test_no_bad_translation(self):
        self.assertRaises(ValueError,d.plan,'She says "Hello" in French','',lambda *_:'Hello')

class TaggedSpeech(unittest.TestCase):
    def test_preserve(self):
        tag='<d>[English] My name is Tellos... I said "Tellos."</d>'
        lines=d.plan('She says '+tag,'Spanish',lambda *_: self.fail())
        self.assertEqual([x.tag() for x in lines],[tag])
        draft='integrated_multimodal_description: [Shot 1] (S1) says <d>[English] My name is T-elos.</d> Then she smiles.'
        self.assertTrue(d.positioned(draft,lines))
        self.assertIn('(S1) says '+tag+' Then she smiles.',d.enforce(draft,lines))

    def test_order_and_sign(self):
        lines=d.plan('A sign reads "Open". She says <d>[English] Well?</d> He replies "Bonjour." Then <d>[日本語] こんにちは！</d>', '',lambda *_: self.fail())
        self.assertEqual([x.words for x in lines],['Well?','Bonjour.','こんにちは！'])
        self.assertFalse(d.positioned(' '.join(x.tag() for x in reversed(lines)),lines))

    def test_translation_and_tag(self):
        lines=d.plan('She says "I love you." Then <d>[English] Good night!</d>', 'Spanish',lambda *_:'Te amo.')
        self.assertEqual([x.tag() for x in lines],['<d>[Spanish] Te amo.</d>','<d>[English] Good night!</d>'])

    def test_malformed(self):
        for bad in ('<d>[English] missing end','<d>[English] </d>','<d>Missing language</d>'):
            with self.assertRaises(ValueError):
                d.plan(bad,'',lambda *_:self.fail())

    def test_ref(self):
        tag='<d>[French] Bonsoir...</d>'
        lines=d.plan(tag,'',lambda *_:self.fail())
        draft=editor.compose('REF2VA',['<Subject 1>', 'test', 'keep', '(S1) says <d>[French] Bonjour</d>','Wind','N/A'])
        corrected=d.enforce(draft,lines)
        self.assertIn('detailed_description:',corrected)
        self.assertIn(tag,corrected)
        self.assertEqual(editor.parse(corrected)[:3],editor.parse(draft)[:3])
