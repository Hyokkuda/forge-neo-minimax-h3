# Project history and credits

[Forge Neo MiniMax H3](../README.md) is a modified distribution of [eduardoabreu81/minimax-h3-forge-neo v0.15.2](https://github.com/eduardoabreu81/minimax-h3-forge-neo). Hyokkuda maintains this version. The changes in this distribution span December 16–24, 2026. See the [AGPL-3.0 license](../LICENSE) and the notices in individual source files.

## How this version integrates with Forge

The upstream release provides the native H3 model implementation, checkpoint handling, video and audio processing, and Forge integration in `forge_h3/`. This distribution retains that backend with changes to model loading, sampling, preview capture, refinement and export.

The original extension registers an always-visible processing script and hooks the Forge preset registry. This version replaces that entry point with [a dedicated tab](../scripts/h3neo_tab.py). The [H3 runner](../h3neo_studio/runtime.py) attaches to H3 render requests. It temporarily selects H3 weights and restores the previous loader settings during cleanup if the H3 selection is still active. It preserves a new selection if the user changed it while rendering.

The two workflows share Forge's process, model cache and GPU. [Native hooks](../forge_h3/native/patches.py) for model detection, loading, unloading, previews and LoRA handling still register at startup. Avoid installing both extensions together. Restart Forge after disabling either one.

This project's [studio modules](../h3neo_studio/) provide the prompt editor, local vision writer, dialogue handling, hardware guidance, downloads, reference slots, model profiles, progress tracking, preview worker, latent enlargement and tiled refinement. The [browser controls](../javascript/) handle navigation, thumbnails, tooltips, progress polling and profile restoration.

## Optional GGUF writer

The GGUF writer uses [llama.cpp](https://github.com/ggml-org/llama.cpp). The extension can download the official Windows runtime on first use. The source archive excludes this runtime and its CUDA libraries. See the [writer guide](GUIDE.md#gguf-writers) for setup, offline use and local storage.

## Workflow references

- [DaSiWa's H3 workflow](https://github.com/darksidewalker/dasiwa-comfyui-workflows/tree/main/C-MMH3) and [DaSiWa's nodes](https://github.com/darksidewalker/ComfyUI-DaSiWa-Nodes) informed the refinement pass. The reference files were `nodes/nodes_minimax_h3_tiled_upscale.py` and `nodes/h3_tiled_sampling.py`. They also credit bbaudio's ComfyUI-MMH3-UltimateUpscale, shiimizu's ComfyUI-TiledDiffusion and Talon Upscale V2.
- [KJNodes Model Preview Override](https://github.com/kijai/ComfyUI-KJNodes) inspired the live motion preview.
- [MiniMax's prompt guide](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills/h3-prompt-writing) informed the writer instructions.
- [Qwen](https://huggingface.co/Qwen) provides the vision models used for optional local drafting. [Abiray](https://huggingface.co/Abiray/MiniMax-H3-GGUF) hosts an INT4 ConvRot text encoder option.

## Upstream acknowledgments

The following list preserves the original project's acknowledgments. It includes projects used for upstream examples and features outside the scope of this video tab.

- **[Forge Neo](https://github.com/Haoming02/sd-webui-forge-classic/tree/neo)** by Haoming02
- **[MiniMax H3](https://github.com/MiniMax-AI/MiniMax-H3)** by MiniMax
- **[ComfyUI](https://github.com/Comfy-Org/ComfyUI)** - reference implementation of the model
- **[PrunaAI](https://huggingface.co/PrunaAI/P-H3-Image-Comfy)** - P-H3-Image and its ComfyUI files; the port follows ComfyUI's native P-H3-Image support
- **[Comfy-Org](https://huggingface.co/Comfy-Org/MiniMax-H3)** - the model files and the turbo LoRAs
- **[FastVideo](https://huggingface.co/FastVideo/FastVideo-FastH3-8-Step-V2)** - FastH3
- **[Wan2GP](https://github.com/deepbeepmeep/Wan2GP)** by DeepBeepMeep - its H3 files, the pDMD and Regenerate 2K methods, and the files they use
- **[LBH-123-AI](https://huggingface.co/LBH-123-AI/Minimax_h3_latent_Upscaler)** - the MiniMax H3 latent upscaler (Apache-2.0)
- **[Sol-H3-VAE](https://huggingface.co/Efficient-Large-Model)** by NVIDIA - the reference of the Sol decoder (Apache-2.0)
- **[Kijai](https://huggingface.co/Kijai)** - the INT8 video VAE and the W4A8 checkpoints
- **[Merserk](https://huggingface.co/Merserk/MiniMax-H3-INT4-ConvRot)** - the INT4 text encoder
- **[unsloth](https://huggingface.co/unsloth/MiniMax-H3-GGUF)** - GGUF checkpoints
- **[madebyollin](https://github.com/madebyollin/taehv)** - the taeh3 live preview decoder
- **[lightx2v](https://github.com/ModelTC/Minimax-H3-Turbo)** - turbo LoRA settings
- **[alibaba-pai](https://huggingface.co/alibaba-pai)** - the Fun ControlNet-Union and the Acc 8-Step LoRAs
- **[akatz-ai](https://huggingface.co/akatz-ai/MiniMax-H3-Character-Swap-LoRA)** - the Character Swap LoRA
- **[alisson-anjos](https://github.com/alisson-anjos/ComfyUI-H3-Text-Encoders)** - the Plato's Key text encoders for H3 (keys at [Alissonerdx/TE-PK-Minimax-H3](https://huggingface.co/Alissonerdx/TE-PK-Minimax-H3)), after [Plato's Key](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key) by Hazy Research; Comfy-Org for the Qwen 3.5 files
- **[TensorForger](https://github.com/TensorForger/ComfyUI-Steppe)** - the Steppe H3 to FLUX.2 latent translator (code under the MIT license, ported into the extension); **[Black Forest Labs](https://huggingface.co/black-forest-labs/FLUX.2-small-decoder)** - the FLUX.2 VAE and its small decoder; **[ostris](https://huggingface.co/ostris/ostris_h3_image_vae)** - the Ostris H3 Image VAE
- **[Krea 2](https://huggingface.co/Comfy-Org/Krea-2)** - the reference pictures in the examples were made with Krea 2 Turbo in Forge Neo

## Breeze TTS 2

The voice worker adapts [Saganaki22/ComfyUI-Breeze-TTS-2 v1.4.8](https://github.com/Saganaki22/ComfyUI-Breeze-TTS-2). The model loader and generation calls draw on loader.py and nodes.py. We removed the ComfyUI casting and interrupt hooks from native.py and runtime.py, and added a separate Forge Python process, local model discovery and audio-slot transfer. int8.py and vendor/ retain the upstream code. See the [Apache 2.0 license](../h3neo_studio/breeze_engine/LICENSE) and individual source headers for BreezeBlue, Qwen, Sesame and Hugging Face credits. Weights are obtained separately from [drbaph](https://huggingface.co/drbaph/Breeze-TTS-2-comfyui). See [Breeze usage](BREEZE.md#credits-and-usage).

The Video Info layout takes inspiration from [bluelovers’ PNG Info Beautify](https://github.com/bluelovers/sd-webui-pnginfo-beautify). The H3 panel uses its own MP4 reader, prompt formatting and controls.
