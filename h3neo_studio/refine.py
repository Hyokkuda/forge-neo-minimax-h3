"""H3 Studio one-step video refinement. Local grids, normalized spatial tents
and overlapping temporal windows follow the supplied DaSiWa H3 reference.
See README for credits and differences. Coordinates below are latent cells.
"""
import numpy as np


def frames(n):
    q,r=divmod(n,5)
    return 17*q + (0,1,5,9,13)[r]


def windows(total, length=30):
    if length<10 or length%5 or total<1:
        raise ValueError("Invalid H3 temporal grid")
    for start in range(0,total,length-5):
        end=min(total,start+length)
        yield start,end
        if end==total:
            break


def starts(size, edge):
    if size<=edge:
        return [0]
    result=list(range(0,size-edge+1,edge-8))
    if result[-1]!=size-edge:
        result.append(size-edge)
    return result


def geometry(h,w,gib):
    # Conservative tiers, not a measurement of available activation memory.
    short,long,length=(52,76,30) if gib>=23 else ((44,60,20) if gib>=16 else (32,44,15))
    th,tw=(long,short) if h>=w else (short,long)
    th,tw=min(th,h),min(tw,w)
    return length,[(x,y,x+tw,y+th) for y in starts(h,th) for x in starts(w,tw)]


def tent(size):
    i=np.arange(size,dtype=np.float32)
    return np.minimum(i+1,size-i)*2/(size+1)


def combine(video,noise,audio,anchors,length,tiles,predict):
    total,h,w=video.shape[-3:]
    out=np.empty_like(video,dtype=np.float32)
    previous=0
    for start,end in windows(total,length):
        f0,f1=frames(start),frames(end)
        a,z=(round(f*audio.shape[-1]/frames(total)) for f in (f0,f1))
        keys=[(pos-f0,v) for pos,v in anchors if f0<=pos<f1]
        if start:
            keys=[(0,out[:,:,start:start+1].copy())]+[(pos,v) for pos,v in keys if pos]
        block=video[:,:,start:end]
        accum=np.zeros_like(block,dtype=np.float32)
        weights=np.zeros((h,w),np.float32)
        for x,y,x1,y1 in tiles:
            sl=(Ellipsis,slice(y,y1),slice(x,x1))
            noisy=block[sl]*.25 + noise[:,:,start:end][sl]*.75
            velocity=predict(noisy,audio[...,a:z],[(pos,v[sl]) for pos,v in keys],start,end,(x,y,x1,y1))
            if velocity.shape!=noisy.shape or not np.isfinite(velocity).all():
                raise RuntimeError('Invalid H3 tile prediction. Disable enhanced refinement to compare.')
            weight=tent(y1-y)[:,None]*tent(x1-x)
            accum[sl]+=(noisy-.75*velocity)*weight
            weights[y:y1,x:x1]+=weight
        if weights.min()<=0:
            raise RuntimeError('Incomplete H3 tile coverage')
        accum/=weights
        overlap=previous-start
        for i in range(overlap):
            alpha=(i+1)/(overlap+1)
            accum[:,:,i]*=alpha
            accum[:,:,i]+=out[:,:,start+i]*(1-alpha)
        out[:,:,start:end]=accum
        previous=end
    return out


def refine(engine,g,video,audio,mm,cancelled):
    import torch
    from PIL import Image,ImageOps
    from forge_h3.keyframes import to_tensor
    from forge_h3.native import lora
    from forge_h3.native.streams import text_token_tags
    mark=g.studio_mark
    total,h,w=video.shape[-3:]
    if not hasattr(g,'studio_context'):
        raise RuntimeError('H3 refinement needs the original sampling context.')
    context,device=g.studio_context
    images=g.studio_endpoints
    size=(w*16,h*16)
    positions=[pos for pos,img in zip((0,frames(total)-1),images) if img is not None]
    if cancelled():
        raise InterruptedError('H3 refinement cancelled')
    if positions:
        mark('Encoding original keyframes at %d × %d'%size)
    encoded=engine._encode_images([to_tensor(ImageOps.fit(img,size,Image.Resampling.LANCZOS))
                                   for img in images if img is not None])
    anchors=[(pos,v.float().cpu().numpy()) for pos,v in zip(positions,encoded)]
    gib=torch.cuda.get_device_properties(device).total_memory/2**30 if device.type=='cuda' else 12
    length,tiles=geometry(h,w,gib)
    count=len(tiles)*len(list(windows(total,length)))
    seed=int(g.seed)
    g.studio_report.update(seed=seed,sigmas=[.75,0.],windows=list(windows(total,length)),
        tiles_px=[[16*i for i in t] for t in tiles],forwards=count,endpoint_frames=positions)
    mark(f'Loading H3 for {count} refinement tiles')
    unet=engine.forge_objects.unet
    mm.load_models_gpu([unet],memory_required=int(min(8,gib*.34)*2**30))
    model=unet.model.diffusion_model
    context=context.to(device)
    tags=text_token_tags(context.shape[1],g.vision_spans)
    timestep=torch.tensor([750.],device=device)
    noise=torch.randn(tuple(video.shape),generator=torch.Generator(device='cpu').manual_seed(seed),
                      device='cpu',dtype=torch.float32).numpy()
    index=0

    def predict(noisy,sound,keys,start,end,rect):
        nonlocal index
        if cancelled():
            raise InterruptedError('H3 refinement cancelled')
        index+=1
        mark(f'Refine tile {index}/{count} | tokens {start}–{end-1} | {len(keys)} anchors')
        data=torch.from_numpy(np.ascontiguousarray(noisy)).to(device)
        aud=torch.from_numpy(np.ascontiguousarray(sound)).to(device)
        kfs=[dict(resolved_frame_index=i,latent=torch.from_numpy(np.ascontiguousarray(v))) for i,v in keys]
        refs=g.refs or []
        payload=dict(seed=seed,keyframes=kfs,refs=refs,
            cond_video_latents=[kf['latent'] for kf in kfs]+[r['latent'] for r in refs if 'latent' in r],
            cond_audio_latents=[r['audio_latent'] for r in refs if r.get('audio_latent') is not None])
        if tags is not None:
            payload['text_token_tags']=tags
        # The original audio is already unscaled. Treat those rows as clean conditioning.
        opts=dict(studio_tile=f"Refine tile {index}/{count}",studio_chunk=True,minimax_h3_item=0,sample_sigmas=timestep.new_tensor([.75,0.]))
        velocity,_=model.forward_streams([data,aud],timestep,context,opts,
            minimax_payload=payload,audio_denoise_mask=torch.zeros_like(aud))
        return velocity.float().cpu().numpy()

    with lora.low_rank(model):
        output=combine(video.float().cpu().numpy(),noise,audio.float().cpu().numpy(),
                       anchors,length,tiles,predict)
    mark(f'Refined {count} tiles | original audio retained')
    return torch.from_numpy(output)
