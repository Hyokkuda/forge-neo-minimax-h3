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
