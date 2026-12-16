# Forge Neo MiniMax H3

Generate video with synchronized audio in a dedicated **MiniMax H3** tab in [Forge Neo](https://github.com/Haoming02/sd-webui-forge-classic/tree/neo). Choose text, a starting frame, an ending frame, both frames, or reference media. The tab has its own model selectors and runs inside Forge without a ComfyUI server or API key.

**v0.1.13-beta** · [Installation](#install-on-windows) · [Model files](#model-files) · [First render](#first-render) · [Release notes](RELEASE.md)

![Completed FL2VA render](docs/screenshots/completed-fl2va-render.webp)

*Five-second FL2VA example with matching opening and closing frames. The player shows the optional 48 FPS export.*

<details>
<summary>Watch the render stages · Sampling and tiled refinement</summary>

During generation, **Generate video** becomes **Interrupt**. The ETA applies to the current stage.

![Sampling progress](docs/screenshots/sampling-progress.webp)

![Tile refinement](docs/screenshots/tile-refinement.webp)

</details>

<details>
<summary>Explore all five modes, prompt editors, model selection and export settings</summary>

These earlier beta screenshots show a separate Interrupt button. Check writer drafts for repeated headings or dialogue before rendering.

![T2VA](docs/screenshots/t2va.webp)

![Separate fields](docs/screenshots/separate-fields.webp)

![I2VA](docs/screenshots/i2va.webp)

![FL2VA](docs/screenshots/fl2va.webp)

![L2VA](docs/screenshots/l2va.webp)

![REF2VA](docs/screenshots/ref2va.webp)

![Vision Prompt Writer](docs/screenshots/vision-prompt-writer.webp)

![Model selection](docs/screenshots/model-selection.webp)

![Sampling and export](docs/screenshots/sampling-and-export.webp)

![All in one draft](docs/screenshots/all-in-one-draft.webp)

![Split draft](docs/screenshots/split-draft.webp)

![Preparing models](docs/screenshots/preparing-models.webp)

</details>

This is a modified distribution of [eduardoabreu81/minimax-h3-forge-neo 0.15.2](https://github.com/eduardoabreu81/minimax-h3-forge-neo), dated December 16, 2026. It reuses the native engine and replaces the original interface and preset registration. The workflow and tiled refinement are informed by [DaSiWa's nodes](https://github.com/darksidewalker/ComfyUI-DaSiWa-Nodes).

## Install on Windows

From Forge Neo, open **Extensions → Install from URL**, enter the repository URL below and install. Disable any previous copy or upstream MiniMax H3 extension first. Restart Forge Neo after installation.

```text
https://github.com/Hyokkuda/forge-neo-minimax-h3.git
```

### Manual installation and setup

1. Close Forge Neo. Disable the original MiniMax H3 extension or move it outside extensions before launching this fork. Both packages use the same Python namespace and loader patches.
2. Extract the release ZIP under Forge Neo’s extensions directory. If using GitHub’s source archive, rename the extracted folder to `forge-neo-minimax-h3`. Check for `extensions/forge-neo-minimax-h3/scripts/h3neo_tab.py`. Leave the original Forge files in place.
3. Put weights in the Forge folders below. Existing subfolders are fine. Download generation models separately or use the built-in downloader. Keep REF2VA in the reference checkpoint's filename so the native loader can distinguish it.
4. Start Forge Neo. The inherited installer requests imageio-ffmpeg 0.6.0 only if a system FFmpeg and the package are both absent. The backend checks Forge internals and comfy-kitchen 0.2.37 or newer. This is a kernel library used by Forge. The tab displays compatibility errors.
5. Open **MiniMax H3**. Leave your image preset and checkpoint alone. Click **Refresh model lists** and select the three shared modules plus the active checkpoint. Use **Check model files**, then **Remember models**. Switch to REF2VA to configure the other checkpoint and LoRA. The saved settings are local to this extension in models.local.json.

## Finding models

All setup panels start closed. Expand **H3 models → Download models**, select one file or writer and check the destination. **Download** transfers the selection directly to the Forge machine using public Hugging Face files. Click **Refresh model lists** after it completes, choose the model and use **Remember models**. Nothing downloads at startup. Existing destinations are never replaced. The downloader uses Forge's huggingface_hub package for metadata and requires internet access. Anyone with access to these controls can start large transfers, so keep Forge access restricted to trusted users.

The downloader stages files under a hidden partial folder, verifies published file hashes and installs the result. Stop waits for the current network operation. Choose the same model again to resume if the source revision has not changed and the server supports ranges. Manual installs and existing Forge paths remain supported. The writer downloads include Transformers weights, tokenizer, processor and configuration. Use a separate subfolder per writer under `models/MiniMax-H3/writer/`. The local loader targets Qwen3-VL Instruct. Arbitrary LLM architectures and GGUF are unsupported.

The default filter looks for H3, MMH3, MiniMax H3, FL2V and REF2V names and directories. Put renamed files in an MMH3 subfolder or select **Show all Forge models**. Current selections remain available when filtering. Filenames are hints only. Use **Check model files** before generating. Unsupported NVFP4 AWQ encoders stay hidden. The linked REF2VA Turbo LoRA uses four steps.

## Model files

The following links are from the supplied upstream release. Choose the checkpoint family you need. Both VAEs are used even with silent export. The regular encoder selector rejects NVFP4 AWQ by default. Use a compatible INT4 ConvRot encoder, the INT8 Convrot encoder below or the H3 BF16 equivalent. A vision writer cannot replace the H3 encoder.

| Part | File | Folder |
| :--- | :--- | :--- |
| H3 checkpoint | [minimax_h3_fl2va_pruned_int8_convrot](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors) | `models/Stable-diffusion` |
| Text encoder | [qwen3vl_32b_minimax_h3_int8_convrot](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors) | `models/text_encoder` |
| Video VAE | [minimax_h3_video_vae_fp16](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/vae/minimax_h3_video_vae_fp16.safetensors) | `models/VAE` |
| Audio VAE | [minimax_h3_audio_vae_fp32](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/vae/minimax_h3_audio_vae_fp32.safetensors) | `models/VAE` |
| Turbo LoRA (optional) | [minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors) | `models/Lora` |
| Ref2VA checkpoint (reference pictures, videos, sounds) | [minimax_h3_ref2va_pruned_int8_convrot](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) | `models/Stable-diffusion` |

## First render

Try T2VA, 4:3, short edge 384, 2 seconds, seed 42, sound enabled, upscaling and sparse attention off. Use 8 steps with the matching FL2VA Turbo LoRA or start at 20 without it. The default sampler is Res Multistep with Simple scheduling, CFG 1, video shift 12 and audio shift 3. A matching reference LoRA is separate. Always check the model's own recipe.

> A small red sailboat crosses a quiet lake from left to right. The camera stays still. Water gently taps the hull.

The result should appear in the video player and under outputs/videos with a JSON settings file. The tab displays stage progress, elapsed time and a stage ETA when enough work has completed. Return to txt2img and try the original image checkpoint afterward. The Forge loader configuration is restored in a finally block. Both workflows share one GPU and the same model cache, so the next image can require a reload. Avoid changing global model controls mid-render. Generate video switches to Interrupt during a render. Stopping is cooperative and can wait until the current operation finishes.

| Mode | Active inputs |
| --- | --- |
| T2VA | Prompt |
| I2VA | Opening image |
| FL2VA | Opening and closing images |
| L2VA | Closing image |
| REF2VA | Up to 9 pictures, 3 videos, 3 audio files, maximum 12 combined |

Only visible media goes into the request. Auto uses the first still's aspect ratio within 2.5 to 1 in either orientation, otherwise 4:3. Both sides round to multiples of 32. Duration snaps to the closest 17n + 5 frames at 24 FPS. The tab shows the actual count. A 10-second request gives 243 frames. Try increasing duration and size separately on a 24 GB card. For reference prompts identify Picture 1, Picture 2 and so on in upload order. Video soundtracks are retained as references. Turn off prompt formatting for a fully custom prompt.

## Enhanced Latent Upscale

1. Place the existing 3D Conv v1 BF16 SafeTensors in `models/latent_upscale_models/MMH3` under Forge. Create the folders if needed. A renamed file is fine. The extension checks the model's tensor layout. The original release is on [Hugging Face](https://huggingface.co/LBH-123-AI/Minimax_h3_latent_Upscaler/tree/main/minimax_h3_latent_upscaler_3d_conv_v1). No weights are bundled.
2. Under **H3 models**, click **Refresh model lists**, select the file and use **Check model files**. Set **Forge frame upscaler** to None. Choosing (off) restores ordinary video decoding. Click **Remember models** to save the latent selection with your other models.

Select the H3 3D latent model under H3 models, set the Forge frame upscaler to None and check Enhanced Latent Upscale. Leave it unchecked for the earlier enlargement path. The extra pass lives entirely inside Forge. For a first comparison use the same seed, images, prompt, 640 × 960, 5 seconds, 8 Turbo steps, video/audio shifts 12/3 and Memory saver on. Keep the lower VRAM enlargement option as it was for your previous run. Disable optional export effects to compare the original MP4s.

The tab captures the first positive context at CFG 1, re-encodes available original frame inputs at target resolution, then performs a single flow endpoint prediction per tile at the recorded sigma 0.75 → 0. The schedule is fixed for this reference preset, independent of the base sampler. A common CPU noise field uses the render seed. Audio conditions the prediction and is kept unchanged for decoding. Local tile predictions are blended with normalized FP32 tent weights. Each later window uses a previously refined token as its starting anchor. The sidecar records sigma, seed, tile bounds in pixels, temporal ranges and number of forwards under enhanced_refinement. Progress reports each tile. Interrupt is cooperative.

The planner uses GPU capacity tiers, not the reference implementation's live budget estimator. On 24 GiB at 1536 × 2304 and 124 frames expect four 832 × 1216 tiles per temporal window, 128 px overlap and windows [0,30), [25,37). Further VRAM pressure is possible. Lower VRAM for latent 2× affects the initial enlargement only. Refinement uses dense native attention and chunked feed-forward. Frame modes have the strongest reference coverage. REF2VA reuses reference conditioning and has no original endpoint images. Visual parity across workflows has not been established. A failed refinement stops the render instead of silently substituting an unrefined output.

The **Lower VRAM** option uses overlapping time windows for the learned enlargement stage. It can affect motion around boundaries. The separate optional FFmpeg export can produce a 48 FPS copy or apply mild sharpening while keeping the original MP4. Both can add artifacts.

Reference design and attribution: darksidewalker/ComfyUI-DaSiWa-Nodes, nodes/nodes_minimax_h3_tiled_upscale.py and nodes/h3_tiled_sampling.py, and the supplied FL2VA trace. The reference credits bbaudio's Comfyui-MMH3-UltimateUpscale, shiimizu's ComfyUI-TiledDiffusion and Talon Upscale V2. This implementation uses the native Forge H3 transformer and the existing extension license. No ComfyUI nodes, models, user input files or traces are bundled.

## Prompt editor

**All in one** keeps the original single box. Disable automatic formatting to submit a custom prompt verbatim. **Separate fields** builds H3 headings at render time. Describe the scene, action and dialogue, then fill in ambient sound and background music. Blank ambience uses a generic scene-matching instruction. For silence enter N/A in both audio fields. REF2VA adds subject definitions, summary and retention analysis. Use the preview in Prompt formatting to inspect the assembled text. Custom formatting can be normalized when switching to fields.

The local writer follows a condensed interpretation of the [MiniMax base guide](https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/base-en.txt) and [reference guide](https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/ref-en.txt). Review generated dialogue, shot times and reference labels before applying a draft. The writer cannot see video frames or hear audio. Describe their intended role in Direction.

## Progress

The live display polls while the tab is visible. Refresh progress also works manually. Percentages and ETA cover the current stage, using completed blocks, tiles or export frames. Unequal temporal windows may skew estimates. Loading and decoding show elapsed time only. Restart Forge and hard-refresh the browser after updating the JavaScript.

## Spoken dialogue

In the optional writer, name the speaker and quote the exact words. Leave Spoken language blank to keep each spoken quote in its original language. For example, `He opens the door and says "Je veux une baguette."` keeps the French line. `Make her say "I love you so much" in Spanish` requests a local translation. The optional override applies to **all** spoken lines. For a mixed-language conversation leave it blank.

The writer uses speech cues, script and vocabulary hints, and local model inference for ambiguous quotes. These can make mistakes, especially with short phrases or quoted signs. The draft status lists detected speech. Check the speaker, translation, delivery and language tags before applying the draft. Automatic repairs may add a missed single line at the end of the scene. Complex mismatches can require another draft. The video model can still mispronounce or change the words. Manual prompts are left under your control. Keep generated audio enabled.

## Optional local writer

For example, place [Qwen3-VL-4B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct/tree/main) in `models/MiniMax-H3/writer/Qwen3-VL-4B-Instruct/`. The folder should contain config.json directly. Keep the H3 text encoder in models/text_encoder.

Place a complete Qwen3-VL-2B-Instruct or 4B-Instruct Transformers snapshot with its processor, tokenizer, configuration and safetensors under models/MiniMax-H3/writer/YourModelName. Refresh and select it under H3 models. This feature uses Forge's installed Transformers package and requires Qwen3VLForConditionalGeneration. It reads still images and direction only. It uses greedy decoding and unloads the writer after drafting. Review the result before replacing the main prompt. GGUF and mmproj files from a standalone chat setup are unsupported. Manual prompts work independently.

## Scope and verification

This beta uses a dedicated processing runner, bypassing unrelated always-on scripts. Standard Forge frame upscalers can write a second larger copy. RIFE interpolation, continuity and timeline editing are outside this version. The inherited native loader hooks register at startup. Restart after disabling the extension to remove them.

Run `python -m unittest discover -s tests` from the extension directory. The packaging host ran 96 passing tests and skipped 4 requiring Torch or Windows. Checks include synthetic model headers, actual FFmpeg audio/video exports, simulated tab events, all five request modes and restoration after an exception. A separate live FL2VA run on an RTX 3090 completed all eight refinement tiles with audio. Other modes, hardware and the optional prompt writer need broader testing.

## Source and license

AGPL-3.0. This archive includes the corresponding source and license. Keep notices and provide corresponding source to users if you distribute or serve a modified version. The new implementation is in scripts/h3neo_tab.py and h3neo_studio. Changes to the upstream integration, keyframes, models, patches and test files are marked. The original project credits follow.
## 📄 Credits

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

## Model diagnostics

Check model files and Generate validate SafeTensors offsets, lengths and CPU safe_open on the selected checkpoint, encoder and VAEs. The console lists every result. Run Check-H3.cmd from the installed extension for a read-only scan of the MMH3 subfolders under text_encoder and VAE, or drop specific SafeTensors files onto it. This uses the standard Windows Forge venv. No files are changed. Size and header validation cannot detect all same-size corruption. Compare SHA256 with the exact source revision for that.

