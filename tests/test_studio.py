import unittest
from unittest.mock import patch
import sys
from types import SimpleNamespace as NS
from pathlib import Path
import tempfile
from PIL import Image
from h3neo_studio import core,runtime
from forge_h3 import integration
from test_contracts import DIT,TE,VIDEO_VAE,AUDIO_VAE,checkpoint

class Studio(unittest.TestCase):
    def test_in_memory_frames(self):
        img=Image.new('RGBA',(320,480))
        inputs=[img,img,None,None,None]
        with patch.object(Image,'open',side_effect=AssertionError('reopened PIL input')):
            files=core.media('FL2VA',inputs)
            self.assertEqual(core.dimensions('Auto',512,files),(512,768))
            first,last,_,_=core.prepare('FL2VA',inputs)
            self.assertEqual(first.mode,'RGB')
            first.thumbnail((64,64))
            self.assertEqual(last[0].size,img.size)
            self.assertEqual(core.prepare('L2VA',inputs)[0],None)
            self.assertEqual(core.prepare('I2VA',inputs)[1],[])

    def test_hidden_media(self):
        inputs=['first','last',['pic'],['vid'],['aud']]
        for mode,expected in zip(core.MODES,[[],['first'],['first','last'],['last'],['pic','vid','aud']]):
            self.assertEqual([x[2] for x in core.media(mode,inputs)],expected)

    def test_limits(self):
        for mode in core.MODES[1:]:
            with self.assertRaises(ValueError):
                core.media(mode,[None]*5)
        for counts in [(10,0,0),(1,4,0),(0,0,4),(9,3,1)]:
            with self.assertRaises(ValueError):
                core.media('REF2VA',[None,None]+[['x']*k for k in counts])

    def test_dimensions(self):
        for seconds in range(1,16):
            self.assertEqual(core.frames(seconds)%17,5)
        self.assertEqual(core.frames(10),243)
        self.assertEqual(core.dimensions('Auto',768,[]),(1024,768))
        self.assertEqual(core.dimensions('16:9',768,[]),(1376,768))

    def test_prompt(self):
        self.assertIn('10.12',core.format_prompt('L2VA','snow',243,True))
        self.assertIn('Picture 2',core.format_prompt('FL2VA','snow',243,True))
        self.assertEqual('snow',core.format_prompt('T2VA','snow',243,False))

    def test_tiny_video_layout(self):
        from h3neo_studio.preview import is_temporal
        self.assertTrue(is_temporal({'7.conv.weight','13.conv.weight','1.weight'}))
        self.assertFalse(is_temporal({'7.weight','1.weight','12.weight'}))

    def test_restore(self):
        original={'checkpoint_info':'image'}
        data=NS(forge_loading_parameters=original)
        dyn=NS(online_lora=False,forge_unet_storage_dtype='fp8')
        opts={'sd_checkpoint_hash':'image'}
        with self.assertRaises(RuntimeError):
            with runtime.isolated_loader(data,dyn,'h3',['vae'],opts):
                self.assertEqual(data.forge_loading_parameters['checkpoint_info'],'h3')
                opts['sd_checkpoint_hash']='h3'
                raise RuntimeError()
        self.assertIs(data.forge_loading_parameters,original)
        self.assertFalse(dyn.online_lora)
        self.assertEqual(opts['sd_checkpoint_hash'],'image')

    def test_backend_requests(self):
        class ImageJob(NS): pass
        with tempfile.TemporaryDirectory() as name:
            root=Path(name)
            modules=[checkpoint(root/f'{i}.safetensors',weights) for i,weights in enumerate([TE,VIDEO_VAE,AUDIO_VAE])]
            src=root/'frame.png'
            Image.new('RGB',(160,96)).save(src)
            mods=NS(processing=NS(StableDiffusionProcessingImg2Img=ImageJob),shared=NS(opts=NS()),
                    images=NS(resize_image=lambda mode,image,w,h:image.resize((w,h))))
            with patch.dict(sys.modules,{'modules':mods}),patch.object(integration.references,'prepare',lambda im,w,h:im):
                for mode in core.MODES:
                    first,gallery,videos,audios=core.prepare(mode,[src,src,[src],[],[]])
                    path=checkpoint(root/(mode+'.safetensors'),DIT)
                    p=(ImageJob if first else NS)(init_images=[first] if first else [],studio_gallery=gallery,
                           studio_checkpoint=NS(filename=path),studio_modules=modules,width=160,height=96,batch_size=124)
                    integration.before_process(p,'Video',True)
                    self.assertEqual(p.h3_request.first_frame,mode in ['FL2VA','I2VA'])
                    self.assertEqual(p.h3_request.last_frame,mode in ['FL2VA','L2VA'])
                    self.assertEqual(p.h3_request.references,int(mode=='REF2VA'))
                    self.assertEqual(p.batch_size,1)

    def test_tab_wiring(self):
        import runpy
        from forge_h3.native import compat
        events={}
        class Component:
            def __init__(self,*args,**kw):
                self.kw=kw
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def click(self,fn,inputs,outputs,**kwargs):
                events[fn.__name__]=inputs,outputs
                return self
            input=click
            change=click
            then=click
        gr=NS(**{k:Component for k in 'Blocks State HTML Group Textbox Row Column Radio Markdown Image File Accordion Button Dropdown Slider Checkbox Video Audio'.split()},update=lambda **kw:kw)
        callbacks=[]
        modules=NS(paths_internal=NS(models_path="."),shared=NS(),script_callbacks=NS(on_ui_settings=lambda f:None,on_ui_tabs=callbacks.append))
        with patch.dict(sys.modules,{'gradio':gr,'modules':modules}),patch.object(compat,'check',return_value=['test']),patch.object(compat,'report',return_value='test'),patch.object(runtime,'inventory',return_value=([[]]*9,{})):
            env=runpy.run_path('scripts/h3neo_tab.py')
            tabs=callbacks[0]()
            self.assertEqual([t[1] for t in tabs],['MiniMax H3','Video Info'])
            self.assertEqual(len(events['view_video'][1]),8)
            for mode in core.MODES:
                self.assertEqual(len(env['change_mode'](mode)),len(events['change_mode'][1]))
            key,go,stop=env['begin_video']()
            self.assertFalse(go['visible'])
            self.assertTrue(stop['visible'])
            self.assertEqual(stop['value'],'Interrupt')
            self.assertFalse(env['stop_video'](key)['interactive'])
            _,go,stop=env['end_video'](key)
            self.assertTrue(go['visible'])
            self.assertFalse(stop['visible'])
            args=events['generate'][0]
            self.assertEqual(len(args),59)
            for index in range(1,4):
                incoming,outgoing=events[f'send_audio_{index}']
                self.assertEqual(incoming[1:],args[18:33])
                self.assertEqual(outgoing[:3],args[30:33])
                self.assertEqual(outgoing[3].kw['label'],'Voice status')
            self.assertIs(events['preview_voice'][0][-1],events['download'][0][0])
            self.assertIs(events['preview_voice'][1][1],incoming[0])
            self.assertEqual([x.kw['type'] for x in args[16:27]],['pil']*11)
            with patch.object(runtime,'job',return_value=('a.mp4','ok')) as execute:
                env['generate'].__globals__['ERROR']=''
                args[0]='FL2VA'
                args[-3]=False
                env['generate'](*args)
                self.assertIs(execute.call_args.args[-1],False)
                self.assertEqual(execute.call_args.args[-10],(*args[16:18],[],[],[]))
                self.assertEqual(len(execute.call_args.args[-9]),9)

            with tempfile.TemporaryDirectory() as tmp:
                profile=Path(tmp)/'models.local.json'
                env['defaults'].__globals__['PROFILE']=profile
                env['save'](*['encoder']*8)
                self.assertEqual(env['defaults']()[8],core.OFF)
                env['save'](*(['encoder']*8+['MMH3/3D.safetensors']))
                self.assertEqual(env['defaults']()[8],'MMH3/3D.safetensors')
                self.assertEqual(len(events['refresh'][0]),10)
                saved=['test'+str(i) for i in range(9)]
                saved[6]=core.OFF
                env['save'](*saved)
                before=profile.read_bytes()
                groups=[[x] for x in saved]
                with patch.object(runtime,'inventory',return_value=(groups,{})),patch.object(env['restore'].__globals__['sources'],'location',return_value='test'):
                    self.assertEqual([x['value'] for x in env['restore'](False)[:9]],saved)
                    self.assertEqual(len(events['restore'][1]),12)
                    self.assertEqual(len(events['save'][0]),11)
                    self.assertEqual(env['restore'](False)[9:11],[{},{}])
                    for flags in ((True,False),(False,True),(True,True),(False,False)):
                        env['save'](*saved,*flags)
                        updates=env['restore'](False)
                        self.assertEqual([x['value'] for x in updates[:-1]],saved+list(flags))
                    before=profile.read_bytes()
                    summary=env['selected_models']
                    self.assertIn('FrameModel',summary('I2VA','FrameModel','Reference','writer','up',True))
                    label=summary('REF2VA','FrameModel','Reference','<writer>','up',True)
                    self.assertIn('Reference',label)
                    self.assertIn('&lt;writer&gt;',label)
                    self.assertIn('2× + refinement',label)
                    self.assertNotIn('FrameModel',label)
                    groups[7]=['other']
                    updates=env['restore'](True)
                    self.assertEqual(updates[7]['value'],core.OFF)
                    self.assertIn(saved[7],updates[-1])
                    self.assertEqual(profile.read_bytes(),before)


    def test_catalog_filters_awq_and_restores_latent(self):
        choices=[[] for _ in range(9)]
        choices[2]=['NVFP4.safetensors','awq','int4']
        choices[8]=['MMH3/3D.safetensors']
        result=core.choices(choices,[None]*8+choices[8])
        self.assertEqual(result[2][0],['int4'])
        self.assertEqual(result[8][1],choices[8][0])
        self.assertEqual(core.choices(choices,[None]*9)[8][1],core.OFF)
