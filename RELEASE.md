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
