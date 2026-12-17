# Forge Neo MiniMax H3

Generate a video with dialogue, ambient sound and music in a single **MiniMax H3** tab inside Forge Neo. Start with a sentence, animate a picture, connect two frames or bring in reference clips. Generation runs locally in Forge. No ComfyUI server or workflow import is required.

**v0.1.21 beta** · [Install](#install) · [Choose models](#choose-models) · [First render](#first-render) · [User guide](docs/GUIDE.md) · [Release notes](RELEASE.md)

[![Two matching frames of Aubera on the left and the finished FL2VA video on the right](docs/demo/result.webp)](docs/demo/forge-neo-h3.mp4)

**[Watch the 25-second demo with sound](docs/demo/forge-neo-h3.mp4)** · [Open the full screenshot](docs/demo/result.webp)

The demo uses the same image at both ends of a five-second shot. Watch the expression change as Aubera speaks, then return to the starting pose. The recording speeds up generation and ends with the finished clip. The render shown took **9 min 38 s** on an RTX 3090 with 24 GB of VRAM. Your timings will vary.

## Install

1. Disable any other MiniMax H3 extension and restart Forge Neo. Two copies can register the same loader hooks.
2. Open **Extensions → Install from URL** and paste the address below.
3. Install, fully restart Forge Neo and open **MiniMax H3 → H3 settings**.

```text
https://github.com/Hyokkuda/forge-neo-minimax-h3.git
```

**Installing from a ZIP?** Extract one folder into Forge Neo's `extensions` directory. Check that `extensions/forge-neo-minimax-h3/scripts/h3neo_tab.py` exists. When updating, keep your private `models.local.json` and `writer-context/` folder.

**Test setup** · Windows 11, Forge Neo 2.34, Python 3.13.12, PyTorch 2.15.0+cu134, 64 GB RAM and an RTX 3090. This is one tested configuration. See [compatibility and troubleshooting](docs/GUIDE.md#troubleshooting) before downloading large models.

## Choose models

Open **Settings → MiniMax H3**. Expand **Download models** to see hardware recommendations and destinations, or point the selectors at files you already have. The image checkpoint at the top of Forge can stay where it is.

| Mode | What you provide | H3 checkpoint |
| --- | --- | --- |
| T2VA | A written scene | FL2VA |
| I2VA | An opening image | FL2VA |
| FL2VA | Opening and closing images | FL2VA |
| L2VA | A closing image | FL2VA |
| REF2VA | Reference images, video or audio | REF2VA |

For any mode, choose the matching checkpoint, **H3 text encoder**, **video VAE** and **audio VAE**. Both VAEs are required even for silent exports. The optional **vision writer** drafts prompts and uses its own model.

Select **Refresh model lists → Check model files → Remember models**. The summary on the video tab shows the selected checkpoint, writer and latent upscale setting. [Manual model links and folders](docs/GUIDE.md#model-files)

## First render

1. Choose **I2VA** and drop in one image. Set **Target seconds** to **5** and **Short edge** to **512**. The slider controls duration, even if your prompt mentions another length.
2. Paste the example below into **All in one** or use **Separate fields** to write the action, sound and music independently.
3. Under **Sampling and output**, try **Res Multistep**, **8 steps** with FL2VA Turbo or **20** without a speed LoRA. Leave upscaling and the optional export copy off for this test.
4. Click **Generate video**. The button changes to **Interrupt** during the render. Find the MP4 and JSON settings in Forge's video output directory. The render status shows the actual path.

```text
[Shot 1] The camera stays still. A breeze lifts the edges of the paper lanterns. The nearest lantern sways gently and settles. A bicycle bell rings once in the distance.
```

## Recreate the demo setup

| Control | Setting |
| --- | --- |
| Mode | FL2VA with matching opening and closing images |
| Duration | 5 seconds on the slider, 124 frames at 24 FPS (5.17 s) |
| Sampling | Res Multistep, Simple, 8 steps, Turbo strength 1 |
| Video / audio shift | 12 / 3 |
| Resolution | 768 px short edge, H3 latent 2× with tiled refinement |
| Output | Generated audio, 24 FPS original and optional interpolated 48 FPS copy |

<details>
<summary><b>Follow the setup in five screenshots</b></summary>

**1 · Add the two frames.** The initial view shows 10 seconds. Set the slider to 5 before drafting.

![Opening and closing frames](docs/demo/frames.webp)

**2 · Check the sampler.** Leave the Forge frame upscaler at None when using H3 latent 2×.

![Sampling and output controls](docs/demo/sampling.webp)

**3 · Give the writer direction.** Quote the exact line and choose a spoken language if needed.

![Direction and language controls](docs/demo/direction.webp)

**4 · Review the draft.** Check the spoken line, then select **Use draft as video prompt**.

![English line and editable draft](docs/demo/draft.webp)

**5 · Start the render.** The completed progress bar here belongs to prompt writing. Click **Generate video** to render.

![Ready to render with motion preview and 48 FPS copy selected](docs/demo/ready.webp)

</details>

[Prompt writing and LoRAs](docs/GUIDE.md#writing-and-references) · [Live preview](docs/GUIDE.md#live-motion-preview) · [Refinement and export](docs/GUIDE.md#detail-and-motion)

## Project history and license

Hyokkuda maintains this modified distribution of [eduardoabreu81/minimax-h3-forge-neo v0.15.2](https://github.com/eduardoabreu81/minimax-h3-forge-neo). The native H3 engine and much of the Forge integration come from that project. This version replaces the original interface and preset registration with a dedicated video tab, model management, prompt editing, previews and a separate render workflow.

[DaSiWa's H3 nodes](https://github.com/darksidewalker/ComfyUI-DaSiWa-Nodes) informed tiled refinement. [KJNodes](https://github.com/kijai/ComfyUI-KJNodes) inspired the motion preview. See [credits and implementation notes](docs/CREDITS.md) and the [GNU AGPL v3 license](LICENSE). Model weights are distributed separately under their respective terms.
