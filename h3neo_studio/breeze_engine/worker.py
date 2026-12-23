"""One preview in Forge's interpreter. No WebUI imports or persistent GPU state."""
import json
from pathlib import Path
import sys
import wave


def load_codec(root, native):
    from .vendor.codec_config import Qwen3TTSTokenizerV2Config
    from .vendor.codec_model import Qwen3TTSTokenizerV2Model
    folder = root / 'audio_tokenizer'
    cfg = native.read_config(folder)
    for key in ('architectures', 'transformers_version'):
        cfg.pop(key, None)
    with native.empty_weights():
        codec = Qwen3TTSTokenizerV2Model(Qwen3TTSTokenizerV2Config(**cfg))
    for name, tensor in native.iter_checkpoint_items(folder):
        native._set_tensor(codec, name, tensor, None)
    native.materialize_meta_buffers(codec)
    return codec.eval().requires_grad_(False).float()


def synthesis(job, native, rt, int8, torch, tokenizer_cls, np):
    root = Path(job['root'])
    device = torch.device('cuda', job['gpu'])
    torch.cuda.set_device(device)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float32
    weights = root / job['weights']
    def policy(key):
        if key.endswith('weight_scale'):
            return None
        return torch.float32 if key in ('lm_head.weight', 'depth_decoder.codebooks_head.weight') else dtype

    codec = load_codec(root, native).to(device)
    with wave.open('source.wav', 'rb') as src:
        samples = np.frombuffer(src.readframes(src.getnframes()), dtype='<i2').astype('float32') / 32768
        if not samples.size or not samples.any():
            raise ValueError("The recording is empty or silent.")
        if len(samples) > src.getframerate() * rt.MAX_REFERENCE_SECONDS:
            raise ValueError("Use a voice sample of 60 seconds or less.")
        reference = rt.encode_reference_audio(codec, torch.from_numpy(samples), src.getframerate())
    tokenizer = tokenizer_cls.from_pretrained(str(root), local_files_only=True, trust_remote_code=False)
    model = native.build_breeze_model(native.read_config(root), 'sdpa')
    quant = int8.scan_checkpoint_quantization(weights)
    if quant:
        int8.replace_quantized_linears(model, quant)
    native.load_breeze_weights(model, weights, dtype_policy=policy)
    model.to(device)
    rt.fix_seed(42)
    segments = (job['transcript'], job['line'], job['instruction'] or rt.DEFAULT_INSTRUCTION)
    cfg = 4.0 if job['instruction'] else 1.0
    embeds, mask, positions, length = rt.build_generation_batch(
        model, tokenizer, cond_segments=rt.ref_segments(*segments),
        negative_segments=rt.ref_segments(*segments, with_instruction=False) if cfg > 1 else None,
        ref_codes=reference, cfg_scale=cfg, device=device)
    # Allow a little over 15s so oversized previews are flagged instead of silently clipped.
    limit = min(210, rt.MAX_SEQ_LEN - 1 - length)
    if limit < 190:
        raise ValueError("Shorten the recording or text to leave room for dialogue.")
    codes = rt.generate_codes(model, inputs_embeds=embeds, attention_mask=mask,
                              base_positions=positions, prefill_len=length, cfg_scale=cfg,
                              params=rt.GenerationParams(max_new_tokens=limit), decode_mode='eager')
    result = rt.decode_codes(codec, codes)
    if not torch.isfinite(result).all():
        raise ValueError("Invalid voice samples. Try BF16 with a clean recording.")
    with wave.open('preview.wav', 'wb') as out:
        out.setparams((1, 2, rt.SAMPLE_RATE, 0, 'NONE', ''))
        out.writeframes((result.clamp(-1,1).numpy()*32767).astype('<i2').tobytes())


def main():
    import torch
    import numpy as np
    from transformers import AutoTokenizer
    from . import native, runtime, int8
    if not torch.cuda.is_available():
        raise RuntimeError('Breeze requires an NVIDIA CUDA device in Forge.')
    if sys.argv[1] == 'speak':
        job = json.loads(Path('request.json').read_text(encoding='utf-8'))
        with torch.no_grad():
            synthesis(job, native, runtime, int8, torch, AutoTokenizer, np)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = 'breeze_engine'
    main()
