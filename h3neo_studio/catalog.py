import re
from pathlib import Path

HF='https://huggingface.co/'
H3=HF+'Comfy-Org/MiniMax-H3/blob/main/'
PATHS=['Stable-diffusion/MMH3','Stable-diffusion/MMH3','text_encoder/MMH3','VAE/MMH3','VAE/MMH3',
       'Lora/MMH3','Lora/MMH3','MiniMax-H3/writer','latent_upscale_models/MMH3']
LINKS=[H3+x+'.safetensors' for x in (
'diffusion_models/minimax_h3_fl2va_pruned_int8_convrot','diffusion_models/minimax_h3_ref2va_pruned_int8_convrot',
'text_encoders/qwen3vl_32b_minimax_h3_int8_convrot','vae/minimax_h3_video_vae_fp16','vae/minimax_h3_audio_vae_fp32',
'loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16','loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16')]
LINKS.extend([HF+'Qwen/Qwen3-VL-4B-Instruct/tree/main',HF+'LBH-123-AI/Minimax_h3_latent_Upscaler/tree/main/minimax_h3_latent_upscaler_3d_conv_v1'])

def location(i):
    from modules import paths_internal
    return str(Path(paths_internal.models_path)/PATHS[i])

def matches(i,name,path=''):
    if i>=7: return True
    s=(name+' '+str(path)).lower().replace('\\','/')
    compact=re.sub('[^a-z0-9]','',s)
    ref='ref2v' in compact
    frame='fl2v' in compact
    if not (ref or frame or 'minimaxh3' in compact or 'mmh3' in compact or re.search(r'(?<![a-z0-9])h3(?![a-z0-9])',s)):
        return False
    if i in (0,5): return not ref or frame
    if i in (1,6): return not frame or ref
    if i==2: return not ('vae' in s or 'upscal' in s or 'audio' in s or 'video' in s)
    if i==3: return 'audio' not in s and ('vae' in s or 'video' in s)
    return 'audio' in s or ('vae' in s and 'video' not in s)

def filtered(lists,paths,saved,show_all=False):
    if show_all: return lists
    return [[x for x in group if x==saved[i] or matches(i,x,paths.get((i,x),''))]
            for i,group in enumerate(lists)]
