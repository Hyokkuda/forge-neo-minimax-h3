# MiniMax H3 user guide

[Back to the quick start](../README.md) · [Model files](#model-files) · [Writing and references](#writing-and-references) · [Live motion preview](#live-motion-preview) · [Detail and motion](#detail-and-motion) · [Troubleshooting](#troubleshooting)

## Model files

Open **H3 settings → Download models**. Check the destination under the selected model before downloading. Hardware recommendations use Forge's GPU and system RAM. **Show all downloads** includes larger and experimental choices. Model size, video length and resolution all affect memory use.

After a download, click **Refresh model lists**. Choose the checkpoint family before applying a checkpoint thumbnail. Select the text encoder and both VAEs, then **Check model files** and **Remember models**. The following links are alternatives for manual installation.

| Part | File | Folder |
| :--- | :--- | :--- |
| H3 checkpoint | [minimax_h3_fl2va_pruned_int8_convrot](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors) | `models/Stable-diffusion` |
| Text encoder | [qwen3vl_32b_minimax_h3_int8_convrot](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors) | `models/text_encoder` |
| Video VAE | [minimax_h3_video_vae_fp16](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/vae/minimax_h3_video_vae_fp16.safetensors) | `models/VAE` |
| Audio VAE | [minimax_h3_audio_vae_fp32](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/vae/minimax_h3_audio_vae_fp32.safetensors) | `models/VAE` |
| Turbo LoRA (optional) | [minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/e5eb578a89295337b8ff433a035929ce0279e0b6/loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors) | `models/Lora` |
| Ref2VA checkpoint (reference pictures, videos, sounds) | [minimax_h3_ref2va_pruned_int8_convrot](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) | `models/Stable-diffusion` |
| INT4 ConvRot encoder | [Abiray H3 encoder](https://huggingface.co/Abiray/MiniMax-H3-GGUF/blob/main/text_encoders/qwen3vl_32b_minimax_h3_int4_convrot.safetensors) | `models/text_encoder` |
| 2× latent upscaler | [H3 3D Conv v1 BF16](https://huggingface.co/LBH-123-AI/Minimax_h3_latent_Upscaler/tree/main/minimax_h3_latent_upscaler_3d_conv_v1) | `models/latent_upscale_models` |
| Optional vision writer | [Qwen3-VL-4B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct/tree/main) | `models/MiniMax-H3/writer/YourModelName` |

Use a compatible H3 encoder such as INT4 or INT8 ConvRot. NVFP4 AWQ encoders are excluded. Keep REF2VA in the reference checkpoint filename so the loader can identify it. Download only the checkpoint families you use.

## Saved models

In **Settings → MiniMax H3**, use **Remember models** to save and verify all nine selections in `models.local.json`. The file lives in `minimax-h3/` beside the Forge `extensions/` folder. Forge's **Apply settings** handles general settings separately.

**First upgrade to Beta 4** · Close Forge, back up your old extension and merge the new files into that same folder. Launch Forge once with the old settings still present. H3 copies missing profiles into the private folder. It leaves existing profiles and the original files alone. Check all nine slots and click **Remember models** after making corrections.

This also preserves `breeze.local.json`, `gguf.local.json`, `writer-context/` and `writer-presets/`. Keep the entire new folder private. Back it up if moving Forge to another drive. Model weights stay where they are. A cached GGUF runtime in `tools/h3-runtime/` still belongs to the extension.

**Restoring a backup** · With Forge closed, back up the current private folder first. Copy your saved `models.local.json` into that folder and restart. If the old file is gone and you have no backup, select your models again once. H3 checks exact names first, then normalized paths and unique filenames. It leaves ambiguous matches for you to choose.

H3 reapplies the saved selections when the panel loads. To discard unsaved edits, click **Restore saved models**. If a saved name is missing, check its folder, click **Refresh model lists**, then restore again before saving.

**📂 Folder** follows the selected model, including files in custom directories registered with Forge. The path hint updates when you change the selection. With no selection the extension prefers an existing populated H3 directory or matching loose files before an empty folder. New downloads use automatic folder detection for the category. Check the destination before starting a download.

Names such as `MMH3`, `MM H3`, `MiniMaxH3`, `MiniMax H3` and `MiniMax-H3` work regardless of capitalization. A model with an H3 filename can sit directly in its normal Forge model directory. For unrelated names use **Show all Forge models**. The extension never moves existing files.

The downloader stages files under a hidden partial folder, verifies published file hashes and installs the result. Stop waits for the current network operation. Choose the same model again to resume if the source revision has not changed and the server supports ranges. Manual installs and existing Forge paths remain supported. The writer downloads include Transformers weights, tokenizer, processor and configuration. Use a separate subfolder per writer under `models/MiniMax-H3/writer/`. Start with Qwen3-VL Instruct. Arbitrary LLM architectures and GGUF are unsupported.

## Writing and references

**All in one** keeps the original single box. Disable automatic formatting to submit a custom prompt verbatim. **Separate fields** builds H3 headings at render time. Describe the scene, action and dialogue, then fill in ambient sound and background music. Blank ambience uses a generic scene-matching instruction. For silence enter N/A in both audio fields. REF2VA adds subject definitions, summary and retention analysis. Use the automatic preview in Prompt details to inspect the assembled text. Custom formatting can be normalized when switching to fields.

The local writer follows a condensed interpretation of the [MiniMax base guide](https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/base-en.txt) and [reference guide](https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/ref-en.txt). Review generated dialogue, shot times and reference labels before applying a draft. The writer cannot see video frames or hear audio. Describe their intended role in Direction.

### Spoken dialogue

A complete tag like `<d>[English] My name is Tellos.</d>` preserves its language, words, spelling and punctuation in the draft. The writer can still describe the speaker, expression and delivery outside the tag. Use ordinary quoted speech for lines you want the language override to translate. Check speaker assignments before rendering. The audio model can still pronounce a word differently.

In the optional writer, name the speaker and quote the exact words. Leave Spoken language blank to keep each spoken quote in its original language. For example, `He opens the door and says "Je veux une baguette."` keeps the French line. `Make her say "I love you so much" in Spanish` requests a local translation. The optional override applies to ordinary quoted lines. For a mixed-language conversation leave it blank.

The writer uses speech cues, script and vocabulary hints, and local model inference for ambiguous quotes. These can make mistakes, especially with short phrases or quoted signs. The draft status lists detected speech. Check the speaker, translation, delivery and language tags before applying the draft. Automatic repairs may add a missed single line at the end of the scene. Complex mismatches can require another draft. The video model can still mispronounce or change the words. Manual prompts are left under your control. Keep generated audio enabled.

### GGUF writers

The optional writer can launch [llama-server](https://github.com/ggml-org/llama.cpp/releases) on loopback, with one slot, a temporary API key and the web interface off. The helper stops after drafting, even on ordinary errors. No pip changes are required. Leave the H3 text encoder selected separately.

1. Keep all GGUF shards and the matching mmproj in a folder under `models/MiniMax-H3/writer/`. Use a separate subfolder for each writer. If your pair already appears in the list, leave it in place.
2. Refresh the model lists, select the writer and click **Remember models**. Select only the first shard. The other parts are checked automatically.
3. Click **Write draft**. On Windows x64, first use downloads the [official llama.cpp b13368 release](https://github.com/ggml-org/llama.cpp/releases/tag/b13368) from GitHub, including CUDA 12.4 libraries for CUDA-enabled NVIDIA systems or a CPU build otherwise. The downloads can be several hundred MB. The progress panel reports transfer progress. Files are checked against the sizes and SHA-256 digests in the GitHub release metadata before extraction. The runner stays under `tools/h3-runtime/` for subsequent drafts. No changes to Forge's Python environment or system CUDA installation are needed.
4. Expand **Writer sampling • per model**. Save edits before drafting. Each selection has its own local preset. Use distinct model filenames. GGUF defaults use temperature 0.7, top P 0.8, top K 20, DRY 0.8, base 1.75 and allowed length 16. These are starting points. Transformers uses greedy decoding by default. DRY, context and GPU layer controls apply only to GGUF.
5. Start with a short direction and one picture. For 27B and 35B writers try context 16384, GPU layers −1 and CPU projector. Reduce context or use fewer GPU layers if memory is tight. Some models cannot run with every llama.cpp build. Inspect errors before changing Forge dependencies.

**Offline and custom installations** · Set `H3_GGUF_OFFLINE=1` in the Forge environment to block the automatic runtime download. A previously cached version still works. Alternatively put a trusted llama-server executable and matching libraries in `tools/llama.cpp/`. On Windows, **Link-GGUF.cmd** is optional for registering existing paths outside the model tree. Other platforms require a compatible local runner. If the official release metadata is unavailable or verification fails, Forge stops setup before loading the writer. A successful startup check only tests the executable. Your particular model architecture, projector and available memory determine whether a draft succeeds.

**Optional TextGen character** · Open the instructions folder and put a trusted character file there as assistant.yaml. Choose the mode, load the draft, review it and save. The importer ignores greetings and adapts the MiniMax assistant's chat preamble. Forge adds its own alignment. Long character contexts can crowd out images or instructions. Try 32768 or more on a supported GGUF if needed. Restore default draft and save for a shorter vision-aware version. Keep writer-context, writer-presets and gguf.local.json private.

**Render checks** · The refinement checkbox under **Settings → MiniMax H3** needs a selected 2× model. Check the summary for 2× + refinement before rendering. Save with Remember models. While testing motion, keep the original FPS and compare at a fixed seed. If the meter stays on Ready, check that javascript/h3neo_progress.js is present and hard-refresh the browser.

### Optional local writer

Place a complete Qwen3-VL-2B-Instruct or 4B-Instruct Transformers snapshot with its processor, tokenizer, configuration and safetensors under models/MiniMax-H3/writer/YourModelName. Refresh and select it in H3 settings. This feature uses Forge's installed Transformers package and requires a native loader for the chosen vision architecture. It reads still images and direction only. It defaults to greedy decoding and unloads the writer after drafting. Review the result before replacing the main prompt. See [GGUF writers](#gguf-writers) for the optional llama.cpp runtime. Manual prompts work independently.

**Vision writer → Instructions and new models** lets you edit the system prompt for each mode. Save before switching. To revert, restore the default draft and save. Your instructions live under `minimax-h3/writer-context/` in the Forge folder. Folder buttons open directories on the Forge machine. The location hints use its configured model root.

The manual Hugging Face check searches recent vision listings. Results are unverified and may miss models with different tags. Community “uncensored” labels are publisher descriptions. Experimental Qwen families require compatible installed Transformers, processor files and unquantized SafeTensors. No remote model code or automatic package upgrades. Avoid upgrading Forge dependencies just to try a writer.

### Extra LoRAs and references

**Extra LoRAs** lets you search 12 cards at a time. Put a matching PNG, JPG or WebP beside the weights, such as `Example.preview.png` for `Example.safetensors`. Select **Search** to load previews. Alternatively click cards in Forge’s txt2img or img2img LoRA browser, then copy the tags from that positive prompt using the corresponding button in H3. Only simple `<lora:name:weight>` tags transfer. Edit strengths in place or remove a line. Use only H3-compatible weights and keep Turbo separate. The copy buttons leave the original prompt intact.

**REF2VA** has independent previews for nine pictures, three videos and three audio clips. Use up to 12 files combined. Fill each type consecutively starting at 1. Clear and replace a slot to change its contents. The writer reads the pictures only.

## Live motion preview

Enable **▶ Live motion preview** before Generate video. A silent, approximate loop appears after the first completed model pass. It spans the clip and updates between passes. It holds the last prediction while refinement and export run, then clears. The result player shows the finished MP4. Early color, motion, identity and fine details can change.

Under **Settings → MiniMax H3**, choose the decoder, update interval, maximum frames, playback FPS, longest side and WebP quality. Use **Apply settings**. For detail try Tiny H3, every pass, 12 frames at 6 FPS, 512 px and quality 88. Existing Forge preview settings take precedence. Use 1 frame for a middle still. Playback speed does not affect the render. A busy worker skips updates. Copying sampled slices from the GPU and decoding on CPU can cost time.

Fast RGB projects H3 latents directly to colors. Tiny H3 runs an optional 24-channel H3 preview decoder on CPU with a reduced internal resolution. Place a compatible taeh3 SafeTensors file under `models/VAE-taesd/` (subfolders supported), restart and select it. Auto prefers `taeh3.safetensors`. Files below 256 MiB in that directory and vae_approx are listed. Incompatible weights fall back to RGB. No extra model is required for Fast RGB. This feature leaves Forge's global previews alone.

**Local bot integration** is disabled by default. Enable the latest.webp option and live preview for a trusted single-user Forge instance. Watch `h3-preview/latest.webp` under the configured Forge video output directory for atomic replacements. Read the entire file and close it promptly. Each replacement contains one self-contained WebP animation or still. The file is shared across jobs and removed on normal completion or interruption. After a crash a stale file may remain, so use only new writes during your job. No Discord connection, token, public route or automatic upload is included.

Inspired by [KJNodes Model Preview Override](https://github.com/kijai/ComfyUI-KJNodes/blob/main/nodes/preview_override_node.py). This Forge implementation uses the extension's H3 latent color projection and tiny decoders. No ComfyUI installation is needed.

## Progress

The live display polls while the tab is visible. Refresh progress also works manually. Percentages and ETA cover the current stage, using completed blocks, tiles or export frames. Unequal temporal windows may skew estimates. Loading and decoding show elapsed time only. Restart Forge and hard-refresh the browser after updating the JavaScript.


## Detail and motion

For a quick test, use a five-second clip with a 384–512 px short edge. Start with Res Multistep and the fixed Simple scheduler. Match Turbo to the checkpoint family. Try 8 steps for FL2VA Turbo, 4 for REF2VA Turbo or 20 without a speed LoRA. Compare one change at a time using the same seed, input frames and prompt.

| Goal | Controls |
| --- | --- |
| Enlarge before decoding | Select the H3 3D latent upscaler. Set **Forge frame upscaler** to **None**. A 768 px short edge becomes 1536 px. |
| Recover fine detail | Enable **Enhanced Latent Upscale**. Look for **Refining tiles** after enlargement. The additional diffusion pass takes more time. |
| Reduce memory use | Enable **Memory saver** for sampling. **Lower VRAM for latent 2×** splits enlargement into overlapping time windows. Motion near a boundary can change. |
| Compare motion | Enable **Smoother motion** for a single 48 FPS video. FFmpeg estimates intermediate frames on the CPU. Leave it off for 24 FPS if you see ghosting around lips and hands. |
| Emphasize outlines | **Mild edge sharpening** adds local contrast in the same MP4. It can make grain or halos more visible. |

**Remember models** also saves the two latent checkboxes. If upgrading from v0.1.19 or earlier, check both choices and save once. Back up your profile before downgrading.

## Video Info

1. In the **MiniMax H3** tab, open **Video export** below the result. Set **H.264 quality · CRF** there. Lower values keep more detail and usually produce larger files. Start with 10 or try 16–18 for smaller files.
2. **Embed prompt and settings in MP4** is on by default. Turn it off before rendering if you want to share the video without its prompt and generation settings. Both choices keep the video folder free of new JSON files.
3. Open the **Video Info** tab beside **MiniMax H3** and drop in a single MP4. Play the video on the left and inspect the highlighted prompt fields and settings on the right. Use **Copy prompt**, **Copy seed** or **Copy settings**. Expand **Original prompt and raw metadata** for the full text.
4. **Send to MiniMax H3** replaces the current prompt in **All in one**. Where available, it restores mode, seed, target seconds, aspect, short edge, steps, sampler, shifts, audio, automatic formatting, CRF, FPS and sharpening. Check your models, LoRAs, upscalers and reference inputs before you render. Your metadata privacy preference stays as you set it.

H3 stores a JSON object in the MP4 comment. It includes your prompt, the formatted render prompt with LoRA tags, model names, seed, mode, sampling settings and export details. Input images, video and voice samples, writer context and local model directories are excluded. Anything you type into the prompt itself is included. One render saves a single MP4 at the selected frame rate.

**This is a record of the settings.** Recreating a shot can still require the same models and reference media. Dropping a file does not apply any settings or run a workflow.

**Older Forge H3 clips** · Start with the MP4 in **Video**. If the embedded comment contains the Forge H3 settings line, the reader separates the prompt, LoRAs and generation settings. **Size**, **Frame rate** and **Frames** describe the exported MP4 when available. **Base size**, **Generated FPS** and **Generated frames** refer to the H3 render before postprocessing. **Equivalent seconds** is a slider value that gives the same H3 frame count. Several values can work. Check models and LoRAs manually. Old Forge module labels may reflect the image tab, so they remain in the original tags.

**Other files** · The reader also displays plain comments and supported MP4 text tags, including some embedded prompt or workflow data from other tools. Select **Legacy JSON** to drop in an older H3 settings file. The extension leaves those files alone. If an editor or sharing site stripped the tags, try the original MP4. The reader limits metadata to 2 MiB.

## Troubleshooting

- **The tab is missing.** Restart Forge fully after disabling duplicate extensions. The native hooks check Forge internals and require comfy-kitchen 0.2.37 or newer. Check the startup console and backend diagnostics.
- **The model list looks empty.** Enable **Show all Forge models**, refresh, then click **Restore saved models** before saving anything. Folder buttons open the selected location on the Forge computer.
- **The writer is unavailable.** Select a complete Transformers folder containing `config.json`. The writer is optional. Manual video prompts work without it.
- **Sampling runs out of memory.** Shorten the clip, reduce the short edge and turn off upscaling before testing again. Avoid changing Forge's global checkpoint during generation.
- **Export fails.** Check FFmpeg availability. If it is missing from PATH, the installer attempts to install imageio-ffmpeg 0.6.0 when that package is also absent.
- **A job appears stuck.** Use **Refresh progress**. **Interrupt** waits for a safe stopping point. Wait for **Generate video** to return before starting another job.

### Model diagnostics

Check model files and Generate validate SafeTensors offsets, lengths and CPU safe_open on the selected checkpoint, encoder and VAEs. The console lists every result. Run Check-H3.cmd from the installed extension for a read-only scan of H3 filenames and folders under text_encoder and VAE, or drop specific SafeTensors files onto it. This uses the standard Windows Forge venv. No files are changed. Size and header validation cannot detect all same-size corruption. Compare SHA256 with the exact source revision for that.

