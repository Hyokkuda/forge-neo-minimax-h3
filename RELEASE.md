# Forge Neo MiniMax H3 v0.1.13-beta

Generate video and audio directly from Forge Neo's MiniMax H3 tab. Choose T2VA, I2VA, FL2VA, L2VA or REF2VA, then select the H3 models separately from your image checkpoint.

## Highlights

- Enhance 2× latent upscaling with tiled diffusion refinement and overlapping time windows while keeping the generated audio.
- Download models inside the tab, filter checkpoints and LoRAs, and save model choices.
- Write a single prompt or edit separate fields, with six sections for REF2VA.
- Draft prompts locally with an optional Qwen3-VL writer. Review quoted dialogue and requested translations before rendering.
- Track progress and stage estimates. Generate video switches to Interrupt while the render is running.

## Tested configuration

An FL2VA test with the 0.1.9 rendering pipeline on an RTX 3090 with 24 GB VRAM used a 640 × 960 base, 124 frames, a pruned INT8 ConvRot checkpoint, INT4 ConvRot encoder and 8-step Turbo LoRA. All eight refinement tiles completed at 1280 × 1920. Performance and memory needs vary by model, resolution and duration.

## Install or update

Close Forge and extract the attached extension ZIP into the extensions folder. Disable the upstream extension first to avoid conflicting loader hooks. Keep models.local.json if updating. Restart Forge, open MiniMax H3, refresh the model lists and check the selected files. See the README for model links and folders.

Model weights are separate. NVFP4 AWQ is disabled. The optional 48 FPS export uses FFmpeg motion interpolation. For bug reports, include the failing stage, Forge version, GPU, mode and dimensions. Remove private paths and prompts from logs before sharing.
