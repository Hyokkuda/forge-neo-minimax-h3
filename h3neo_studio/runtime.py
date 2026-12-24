"""One Forge job under the shared GPU lock. No web service or external task runner."""
import gc
import secrets
import traceback
from contextlib import contextmanager
from pathlib import Path
from threading import Event, Lock
from . import core

ACTIVE=Event()
_render_lock=Lock()
_cancelled=set()
_current=None


def interrupt(ticket):
    from modules import shared
    with _render_lock:
        if ticket:
            _cancelled.add(ticket)
            if _current == ticket:
                shared.state.interrupt()


def release(ticket):
    with _render_lock:
        _cancelled.discard(ticket)



def inventory(refresh=False, saved=None, show_all=False):
    from modules import paths_internal,sd_models
    from modules_forge import main_entry
    if refresh:
        main_entry.refresh_models()
    checkpoints=list(sd_models.checkpoints_list)
    modules={str(k):str(v) for k,v in main_entry.module_list.items()}
    root=Path(paths_internal.models_path)
    from .catalog import writers
    folders=writers(root)
    networks=None
    try:
        import networks
        if refresh:
            networks.list_available_networks()
        loras=list(networks.available_networks)
    except (ImportError,AttributeError):
        loras=[x.stem for x in (root/'Lora').rglob('*.safetensors')]
    from . import latent
    lists=[checkpoints,checkpoints,*[list(modules)]*3,loras,loras,list(folders),list(latent.catalog())]
    if saved is not None and not show_all:
        from .catalog import filtered
        paths={(i,k):v for i in (2,3,4) for k,v in modules.items()}
        for i in (0,1):
            for k,obj in sd_models.checkpoints_list.items():
                paths[i,k]=getattr(obj,'filename','')
        if networks is None or not hasattr(networks,'available_networks'):
            for file in (root/'Lora').rglob('*.safetensors'):
                paths[5,file.stem]=paths[6,file.stem]=file
        for i in (5,6):
            for k,obj in getattr(networks,'available_networks',{}).items():
                paths[i,k]=getattr(obj,'filename','')
        lists=filtered(lists,paths,saved)
    return lists,modules


def resolve(mode,selections):
    from modules import sd_models
    from forge_h3.models import resolve_components
    lists,modules=inventory()
    ids=[int(mode=='REF2VA'),2,3,4]
    for i in ids:
        if not selections[i] or selections[i] not in lists[i]:
            raise ValueError('Select '+core.LABELS[i]+' under H3 models. Refresh the list if needed.')
    info=sd_models.checkpoints_list[selections[ids[0]]]
    paths=[str(Path(modules[selections[i]]).resolve()) for i in ids[1:]]
    from .validate import validate
    validate(zip(("Checkpoint","Text encoder","Video VAE","Audio VAE"),[info.filename,*paths]))
    components=resolve_components(info.filename,paths)
    expected='ref2va' if mode=='REF2VA' else 'fl2va'
    if components.mode!=expected:
        raise ValueError('Use a '+expected.upper()+' checkpoint. REF2VA must appear in the reference filename.')
    lora=selections[6 if mode=='REF2VA' else 5]
    if lora and lora!=core.OFF and lora not in lists[5]:
        raise ValueError('Refresh the LoRA list or turn the LoRA off.')
    return info,paths,lora


@contextmanager
def isolated_loader(data,dynamic,info,paths,opts):
    previous_hash=opts.get("sd_checkpoint_hash")
    had_hash="sd_checkpoint_hash" in opts
    dtype=getattr(dynamic,"forge_unet_storage_dtype",None)
    previous=data.forge_loading_parameters
    online=dynamic.online_lora
    selected=dict(checkpoint_info=info,additional_modules=paths,unet_storage_dtype=None)
    try:
        data.forge_loading_parameters=selected
        dynamic.online_lora=True
        yield
    finally:
        # Preserve a new selection if the user changed the image model during a render.
        if data.forge_loading_parameters is selected:
            data.forge_loading_parameters=previous
            dynamic.online_lora=online
            dynamic.forge_unet_storage_dtype=dtype
            if had_hash:
                opts["sd_checkpoint_hash"]=previous_hash
            else:
                opts.pop("sd_checkpoint_hash",None)


def runner(audio,shift,videos,audios,upscale):
    from modules import scripts
    from forge_h3 import integration
    class H3Runner(scripts.ScriptRunner):
        def before_process(self,p,*args,**kw):
            integration.before_process(p,'Video',audio,shift,ref_videos=videos,ref_audios=audios,upscale=upscale)
            if not p.h3_request or p.h3_request.output!='Video':
                raise ValueError('Choose a MiniMax H3 video checkpoint.')
        def process(self,p,*args,**kw):
            integration.process(p)
        def process_before_every_sampling(self,p,*args,**kw):
            integration.before_sampling(p,kw['noise'])
        def post_sample(self,p,ps,*args,**kw):
            integration.after_sampling(p)
        def postprocess(self,p,processed,*args,**kw):
            integration.postprocess(p,processed)
    return H3Runner()


def render(mode,prompt,aspect,short,seconds,seed,steps,vs,aus,strength,sampler,audio,auto,up,scale,sparse,inputs,models,chunked=False,crf=10,reserve=True,smooth=False,sharpen=False,enhance=False,adapters="",preview_ticket=None):
    from modules import processing,shared,paths_internal
    from modules_forge import main_entry
    from forge_h3 import upscale,contracts
    from forge_h3.native import patches
    files=core.media(mode,inputs)
    width,height=core.dimensions(aspect,short,files)
    n=core.frames(seconds)
    text=core.format_prompt(mode,prompt,n,auto)
    seed=secrets.randbits(32) if seed.strip() in ('','-1') else int(seed)
    if not 0<=seed<2**32:
        raise ValueError('Use a seed between 0 and 4294967295 or -1 for random.')
    from . import latent
    latent_path=latent.resolve(models[8])
    if enhance and not latent_path:
        raise ValueError('Enhanced Latent Upscale requires a 2× H3 latent model under H3 models.')
    if latent_path and upscale.settings(up,scale):
        raise ValueError('Choose one upscaler. Set Forge frame upscaler to None for latent 2×.')
    factor=2 if latent_path else 1
    info,paths,lora=resolve(mode,models)
    detail='2× + tiled refinement' if enhance else ('2× only' if latent_path else 'off')
    print(f'[MiniMax H3] {mode} | seed {seed} | latent {detail} | lower VRAM {chunked} | 48 FPS copy {smooth}')
    from .visual import tags
    extra_tags=tags(adapters,lora,text)
    if extra_tags:
        text+=" "+extra_tags
    if lora and lora!=core.OFF:
        text+=f' <lora:{lora}:{strength:g}>'
    first,gallery,videos,audios=core.prepare(mode,inputs)
    from . import output
    folder=output.folder(shared.opts,getattr(paths_internal,'data_path',''))
    folder.mkdir(parents=True,exist_ok=True)
    cls=processing.StableDiffusionProcessingTxt2Img
    extra={}
    if first is not None:
        cls=processing.StableDiffusionProcessingImg2Img
        extra=dict(init_images=[first],resize_mode=1,denoising_strength=1.)
    from modules.sd_models import model_data
    with isolated_loader(model_data,main_entry.dynamic_args,info,paths,shared.opts.data):
        p=cls(prompt=text,negative_prompt='',seed=seed,batch_size=n,n_iter=1,
              width=width,height=height,steps=int(steps),cfg_scale=1.,distilled_cfg_scale=float(vs),
              sampler_name=sampler,scheduler='Simple',outpath_samples=str(folder),outpath_grids=str(folder),
              do_not_save_grid=True,do_not_save_samples=True,styles=[],**extra)
        try:
            p.studio_sparse=dict(percent=(.2,1.),tau=1.3,min_tokens=4096,dense_blocks='',extra_tokens=256,verbose=False) if sparse else None
            p.studio_checkpoint=info
            p.studio_crf=int(crf)
            p.studio_modules=paths
            p.studio_latent=(latent_path,chunked) if latent_path else None
            p.studio_enhance=bool(enhance)
            p.studio_report={}
            p.studio_endpoints=(first.copy() if first is not None else None,
                                gallery[0].copy() if mode in ('L2VA','FL2VA') else None) if enhance else ()
            p.studio_mode=mode
            p.studio_gallery=gallery
            p.scripts=runner(audio,float(aus),videos,audios,upscale.settings(up,scale))
            p.script_args=(0,)
            from h3neo_studio.watch import monitor
            p.studio_reserve=bool(reserve)
            if preview_ticket:
                try:
                    from .preview import Motion
                    p.studio_motion=Motion(preview_ticket,shared.opts,folder,paths_internal.models_path)
                except Exception as exc:
                    print('[H3 preview] unavailable:',exc)
            with monitor() as p.studio_mark:
                p.studio_mark(f'0.1.28.1 | extra sampling reserve {3 if reserve else 0} GiB')
                result=processing.process_images(p)
            path=getattr(result,'video_path',None)
            if not path or not Path(path).is_file():
                raise RuntimeError('Interrupted or no MP4 returned. '+str(getattr(result,'comments','')))
            if smooth or sharpen:
                from forge_h3.media import find_ffmpeg
                try:
                    with monitor() as mark:
                        copy=output.finish(path,n,smooth,sharpen,crf,
                            find_ffmpeg(getattr(shared.opts,'h3_ffmpeg_path','')),
                            lambda: shared.state.interrupted,mark)
                    return copy,f"{mode} · {48 if smooth else 24} FPS copy · latent {detail} · seed {seed}\n{copy}\nOriginal 24 FPS (compare for motion artifacts): {path}" 
                except Exception as exc:
                    return str(path),f"Original saved: {path}\nOptional export failed: {exc}"
            return str(path),f'{mode} · {Path(paths[0]).name} · {width*factor} × {height*factor} · {core.timing(seconds)} · latent {detail} · seed {seed}\n{path}'
        finally:
            if getattr(p,'studio_motion',None):
                p.studio_motion.close()
            patches.end_sampling()
            contracts.set_pending_error(None)
            engine=getattr(p,'sd_model',None)
            if getattr(engine,'is_h3',False) and getattr(engine,'generation',None) is not None:
                engine.release_generation()
            p.close()


def _expected_stop(exc,ticket,state):
    """Forge can iterate a missing sampler result after a stop before step one."""
    if not ticket:
        return False
    with _render_lock:
        requested=ticket in _cancelled
    if not requested and getattr(state,'interrupted',False) is not True:
        return False
    if isinstance(exc,InterruptedError) or type(exc).__name__ in ('InterruptedException','InterruptProcessingException'):
        return True
    if not isinstance(exc,TypeError) or str(exc)!="'NoneType' object is not iterable":
        return False
    tb=exc.__traceback__
    if tb is None:
        return False
    while tb.tb_next:
        tb=tb.tb_next
    frame=tb.tb_frame
    return (frame.f_code.co_name=='process_images_inner'
            and frame.f_locals.get('samples_ddim',False) is None)


def job(fn,*args,ticket=None,live_preview=False):
    from modules import shared
    from modules.call_queue import queue_lock
    from modules_forge import main_thread
    def work():
        global _current
        shared.state.begin(job='MiniMax H3')
        from .meter import meter
        ACTIVE.set()
        success=False
        cancelled=False
        try:
            meter.start(args[6] if fn is render else 0)
            if ticket:
                with _render_lock:
                    if ticket in _cancelled:
                        cancelled=True
                        return None,'Video generation cancelled before starting.'
                    _current=ticket
            result=fn(*args,preview_ticket=ticket) if live_preview and fn is render else fn(*args)
            success=bool(result[0])
            return result
        except Exception as exc:
            if _expected_stop(exc,ticket,shared.state):
                cancelled=True
                print('[MiniMax H3] Video generation cancelled.')
                return None,'Video generation cancelled. You can start another render.'
            traceback.print_exc()
            return None,str(exc) or type(exc).__name__
        finally:
            if ticket:
                with _render_lock:
                    _current=None
            meter.finish(success,cancelled)
            ACTIVE.clear()
            shared.state.end()
            gc.collect()
    with queue_lock:
        return main_thread.run_and_wait_result(work) or (None,str(main_thread.last_exception))


def progress():
    from .watch import snapshot
    return snapshot() if ACTIVE.is_set() else 'No H3 job is running.'
