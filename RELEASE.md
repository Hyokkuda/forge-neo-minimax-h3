# Forge Neo MiniMax H3 v0.4.1-beta

**December 24, 2026** · [Installation](README.md#install) · [Video Info](docs/GUIDE.md#video-info) · [Saved models](docs/GUIDE.md#saved-models)

## What changed since v0.2.0-beta?

- **One video per render.** Choose 48 FPS and you’ll get one interpolated MP4. Leave it off for a single 24 FPS MP4. Sharpening and frame upscaling go into the same file. Your old videos stay untouched.
- **Video Info.** Drop an MP4 into the new tab beside MiniMax H3. Play it on the left and see the prompt, seed and settings on the right. Copy individual values or click **Send to MiniMax H3**. Check the models, LoRAs and reference files before rendering.
- **Older videos.** Video Info recognizes the plain-text H3 settings at the end of older Forge prompts. It separates the generated frame count from the exported frame rate. If you saved settings separately, select **Legacy JSON**. Missing information can’t always be recovered.
- **A cleaner output folder.** H3 now saves generation details inside the MP4 by default. Anyone with that file can read the prompt. For a private render, turn off **Video export → Embed prompt and settings in MP4** before generating.
- **A little less scrolling.** Generate video is back at the top. Find **Enhanced Latent Upscale** beside the latent upscaler in **Settings → MiniMax H3**. The H.264 quality slider is under **Video export**, below the player.
- **Settings that survive updates.** The first launch imports your saved models, Breeze choice, GGUF links, writer presets and instructions into the private `minimax-h3/` directory beside Forge’s `extensions/` folder. Existing settings there take priority.

## Updating from Beta 2, Beta 3 or Beta 4

You can go straight to **v0.4.1-beta**. Some Beta 2 installations show `0.1.28.1` in the console.

1. Back up the existing extension, including any local settings. Keep the original folder in place for the first launch after the update.
2. If you installed through Forge, use **Extensions → Installed** to update. For a manual install, close Forge and merge the full ZIP into Forge’s `extensions/` folder. Keep one copy of `forge-neo-minimax-h3`. Keep `tools/h3-runtime/` to reuse the downloaded GGUF runtime.
3. Fully restart Forge and press **Ctrl + F5**. Check the version above the video controls. Open **Settings → MiniMax H3 → Restore saved models** and check the selections before clicking **Remember models**.

If your previous profile was already deleted, restore it from a backup or reselect the models once.

---

# Forge Neo MiniMax H3 v0.4.0-beta

**December 24, 2026** · [Install](README.md#install) · [Saved models](docs/GUIDE.md#saved-models) · [Video Info](docs/GUIDE.md#video-info)

## Beta 4 · One MP4 per render

- **Video Info** now puts a playable source beside highlighted prompt sections and a compact settings table. Copy the prompt, seed or settings, or use **Send to MiniMax H3** to reuse supported values. Select **Legacy JSON** for older sidecars.
- **Video export** saves only the selected 24 or 48 FPS result. Sharpening and the Forge frame upscaler apply to the same file. Your older videos stay untouched.
- **Saved models** survive extension folder replacements after migration. H3 can also recognize a unique filename after a folder move or a change in Forge’s checkpoint display name.

## Updating from Beta 3

Back up the existing extension and close Forge. Extract the update ZIP directly inside `extensions/forge-neo-minimax-h3/` or merge the full ZIP into `extensions/`. Keep your previous settings in place for the first launch. Restart Forge, press **Ctrl + F5** and check **Settings → MiniMax H3 → Restore saved models**.

Your private settings now live in `minimax-h3/` beside `extensions/`. Keep this directory out of GitHub. H3 imports missing files only. Weights and the optional local GGUF runtime stay where they were.

---

# Forge Neo MiniMax H3 v0.3.0-beta

[Installation](README.md#install) · [Video Info](docs/GUIDE.md#video-info) · [User guide](docs/GUIDE.md)

## Beta 3 · Video Info and a cleaner generation tab

- **Generate video** now comes first in the result column. During a render it still switches to **Interrupt**.
- **Enhanced Latent Upscale** sits below the H3 latent model in **Settings → MiniMax H3**. Use **Remember models** to save the refinement and lower VRAM options.
- **Video export** below the player groups H.264 quality, metadata, 48 FPS interpolation and sharpening. The default CRF stays at 10.
- **Video Info** reads the prompt, seed and settings from new H3 MP4s. It can also display older MP4 comments and read older H3 JSON files. Existing files stay where they are.
- **One file per export.** H3 embeds generation details in each MP4 by default. It no longer writes separate JSON files for videos. Anyone with the MP4 can read these details. For private prompts, turn off **Embed prompt and settings in MP4** before generating.
- **Version display.** Check the model summary on the MiniMax H3 tab for the installed version.

## Updating from Beta 2

Close Forge Neo. Extract the extension into your existing `extensions/forge-neo-minimax-h3` installation, keeping one copy of that folder. Preserve your local model selections, writer context, presets and cached runtime. Restart Forge Neo and press **Ctrl + F5**. No new video dependencies are required.

---

# Forge Neo MiniMax H3 v0.2.0-beta

**December 24, 2026** · [Release and video demo](https://github.com/Hyokkuda/forge-neo-minimax-h3/releases/tag/v0.2.0-beta) · [Installation](README.md#install) · [GGUF setup](docs/GUIDE.md#gguf-writers) · [User guide](docs/GUIDE.md)

If your progress bar sat at **Ready · 0:00** while Forge was clearly busy in the console, this update is for you. I also fixed the writer dropping words from dialogue, including the names I’d spelled out just to get the pronunciation right. XD

**Already installed Beta 2?** The original ZIP and Forge console may show the internal version `0.1.28.1`. If you installed the ZIP from this release, you already have Beta 2.

## What changed since v0.1.26

- **Progress and previews.** The missing refresh script is back. The elapsed time, stage and preview update while the tab is visible. The preview uses the available width, and Tiny H3 can decode up to 512 px on the long edge.
- **Refinement is easier to check.** Look beside **Generate video** for **Enhanced Latent Upscale**. If the summary says **2× only**, H3 will enlarge the video and skip the extra detail pass. Turn refinement on if you want it, then click **Remember models**.
- **GGUF vision writers.** Keep the model, all its shards and the matching mmproj in one writer subfolder. On Windows x64, the first **Write draft** downloads the local llama.cpp runtime from GitHub if needed. This can take several hundred MB. Future drafts reuse it. You can still use Transformers or write prompts yourself.
- **Per-model writer settings.** Save sampling preferences for each writer and import a TextGen character from a local `assistant.yaml`.
- **Dialogue spelling.** This is the new fix since v0.1.28. The writer keeps complete tags like `<d>[English] My name is Tellos.</d>` intact in the draft. Use ordinary quotes when you want the language override to translate a line. H3 can still pronounce words differently in the final audio.

## Updating

1. Close Forge Neo. Back up `models.local.json`, `breeze.local.json`, `gguf.local.json`, `writer-context/` and `writer-presets/` if you have them.
2. Update the existing extension through Forge Neo. For a manual update, download [Forge-Neo-MiniMax-H3-v0.2.0-beta.zip](https://github.com/Hyokkuda/forge-neo-minimax-h3/releases/download/v0.2.0-beta/Forge-Neo-MiniMax-H3-v0.2.0-beta.zip) and extract it into Forge Neo’s `extensions` folder. Keep one copy of `forge-neo-minimax-h3`. Leave your model files and cached runtime in place.
3. Restart Forge and press **Ctrl + F5**. Open MiniMax H3 and check your selected models and refinement setting. You can keep your existing Python environment.

## Quick checks

If the timer stays at zero, check that `javascript/h3neo_progress.js` exists. If Forge reports a missing `forge_h3` module, make sure the `forge_h3` and `scripts` folders sit side by side. The release ZIP includes both folders.

This is a beta. If something breaks, please [open an issue](https://github.com/Hyokkuda/forge-neo-minimax-h3/issues) with your GPU, Forge version, generation mode and relevant console lines. Remove private paths and credentials first.

---

# Forge Neo MiniMax H3 v0.1.28-beta

On Windows x64, the first GGUF draft can install its own llama.cpp runner and matching runtime libraries. Existing linked runners and projector registrations still work. Model files stay on your machine. Separate writer subfolders are recommended. Setup checks run before Forge unloads models. [GGUF instructions](docs/GUIDE.md#gguf-writers)

# Forge Neo MiniMax H3 v0.1.27-beta

Restores the browser progress script in incomplete installations. The preview fills the available result area while retaining aspect ratio. Tiny H3 can decode up to 512 px on the long edge. The refinement checkbox is beside Generate video. Existing profile choices remain intact.

[Experimental GGUF writers](docs/GUIDE.md#gguf-writers) use an optional local llama.cpp worker. Added editable writer presets, shorter vision-aware instructions and local TextGen character import. Keep private configuration out of GitHub.

# Forge Neo MiniMax H3 v0.1.26-beta

The Breeze panel marks the transcript as required and explains each field on hover. Sound examples now insert cues into either text box. The heading shows the destination. The README includes a [voice demo](docs/demo/breeze-tts.mp4).

# Forge Neo MiniMax H3 v0.1.25-beta

Breeze now uses parentheses for English sound cues and square brackets for Chinese. The buttons distinguish documented examples from experimental suggestions. Typed dialogue keeps its original punctuation.

# Forge Neo MiniMax H3 v0.1.24-beta

Manage Breeze models under **Settings → MiniMax H3 → Breeze TTS 2**. In REF2VA, click a sound example to insert it, expand Voice direction for whole-line instructions, save a WAV or send the preview to Audio 1, 2 or 3. [Voice guide](docs/BREEZE.md)

# Forge Neo MiniMax H3 v0.1.23-beta

[Optional voice previews](docs/BREEZE.md) in REF2VA now use Forge's Python. Select an existing Breeze checkpoint or download one from the panel in this earlier version. No WSL installer required. Experimental, pending Windows CUDA testing.

# Forge Neo MiniMax H3 v0.1.21-beta

**December 16, 2026** · [Installation](README.md#install) · [Demo](docs/demo/forge-neo-h3.mp4) · [User guide](docs/GUIDE.md)

## Changes since v0.1.13

- Open **H3 settings** from the video tab. Filter checkpoints and LoRAs, browse thumbnails, open model folders and download recommended models.
- Add extra LoRAs per video or copy compatible tags from a Forge image prompt. Keep the Turbo LoRA in settings.
- Place REF2VA inputs in individual numbered slots. Each file type begins at slot 1.
- Review the selected checkpoint, writer and latent refinement setting above the video controls.
- Watch a silent motion preview during sampling. Choose Fast RGB or a compatible Tiny H3 decoder in settings.
- Save and restore model selections and the two latent options. Saved profiles are reapplied after the interface loads.
- Interrupting before the first sampling step can leave Forge with an empty sampler result. v0.1.21 recognizes that cancellation and keeps unrelated failures visible.

## Upgrading

Keep `models.local.json` and `writer-context/` private. Restart Forge Neo and hard-refresh your browser. If upgrading from v0.1.19 or earlier, check the two latent options and click **Remember models** once. Back up the profile before downgrading.

## Verification

Run `python -m unittest discover -s tests` in the extension folder. The recorded FL2VA demo illustrates one Windows setup. Other GPUs and modes need broader testing. When reporting a problem, include the Forge and extension versions, GPU, mode, dimensions, duration, stage and relevant console lines. Remove private paths and credentials.

[Project history and upstream credits](docs/CREDITS.md) · [License](LICENSE)
