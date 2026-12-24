"""Forge destination and one-pass H.264 export options."""
from pathlib import Path


def folder(opts, root):
    configured = getattr(opts,'outdir_samples','') or getattr(opts,'outdir_videos','')
    return (Path(configured).expanduser() if configured else Path(root or '.')/'outputs'/'videos').resolve()


def filters(count, smooth, sharpen):
    chain = []
    if smooth:
        chain.extend(["tpad=stop_mode=clone:stop=3",
                      "minterpolate=fps=48:mi_mode=mci:me_mode=bilat:me=epzs:mb_size=16:search_param=16",
                      f"trim=end_frame={2*count-1}"])
    if sharpen:
        chain.append("unsharp=5:5:0.45:3:3:0")
    return ",".join(chain)
