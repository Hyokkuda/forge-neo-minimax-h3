"""Request-local video latent enlargement. All dimensions here are latent cells."""
from pathlib import Path
from .core import OFF


def catalog(root=None):
    if root is None:
        from modules import paths_internal
        root=Path(paths_internal.models_path)/'latent_upscale_models'
    return {str(p.relative_to(root)):p for p in root.rglob('*.safetensors') if p.is_file()}


def resolve(name):
    if not name or name==OFF:
        return None
    path=catalog().get(name)
    if not path:
        raise ValueError('Refresh the latent model list and select a 3D H3 upscaler.')
    from forge_h3.models import read_header
    from forge_h3.native.latent_upscaler import is_upscaler
    from .validate import validate
    validate([('H3 3D upscaler',path)])
    if not is_upscaler(read_header(str(path))):
        raise ValueError('Expected MiniMax H3 3D Conv v1 weights, BF16 or FP16.')
    return str(path)


def windows(total,chunked):
    # Take the central 8 latent frames with up to 4 extra frames on each side.
    if not chunked or total<=16:
        yield 0,total,0,total
        return
    for i in range(0,total,8):
        j=min(i+8,total)
        yield max(0,i-4),min(total,j+4),i,j


def enlarge(video,path,chunked,apply,cancelled):
    batch,channels,t,h,w=video.shape
    if channels!=24 or t<1:
        raise ValueError('Unexpected MiniMax H3 video latent shape.')
    target=(batch,channels,t,h*2,w*2)
    print(f'[MiniMax H3] Latent 2x • {w*16}x{h*16} -> {w*32}x{h*32} • {t} latent frames • {path}')
    output=None
    for a,b,i,j in windows(t,chunked):
        if cancelled():
            raise InterruptedError('H3 latent upscaling interrupted.')
        block=apply(video[:,:,a:b].contiguous(),h*2,w*2,path)
        if tuple(block.shape)!=(batch,channels,b-a,h*2,w*2):
            raise ValueError('The latent upscaler returned unexpected dimensions.')
        if i==0 and j==t:
            return block
        if output is None:
            output=block.new_empty(target)
        output[:,:,i:j]=block[:,:,i-a:j-a]
    return output
