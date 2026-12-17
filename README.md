# Forge Neo MiniMax H3

Generate video with dialogue, ambient sound and music in a dedicated **MiniMax H3** tab inside Forge Neo. Start with a text prompt, animate a picture, connect two frames or bring in reference images, videos and audio.

Generation runs locally inside Forge Neo. **No ComfyUI installation, external WebUI or workflow import is required.**

**v0.1.21 beta** · [Install](#install) · [Choose models](#choose-models) · [First render](#first-render) · [User guide](docs/GUIDE.md) · [Release notes](RELEASE.md)

## 🎬 Video demonstration

https://github.com/user-attachments/assets/0955dda2-4707-490b-9cbf-59eeec150c62

> **25-second demonstration** · Generation accelerated · Final result at normal playback speed with generated audio.

The demonstration uses the same image at both ends of a five-second shot. Watch Aubera's expression change as she speaks before returning to her original pose.

The render shown took **9 minutes and 38 seconds** on an NVIDIA GeForce RTX 3090 with 24 GB of VRAM while simultaneously recording the demonstration. Under normal conditions, a similar five-second video takes approximately **5-6 minutes** on the same system, including enhanced latent upscaling and 48 FPS interpolation.

Generation times will vary depending on hardware, resolution, duration, selected models and background GPU activity.

📷 [View the full interface screenshot](docs/demo/result.webp)

## ✨ Features

- 🎥 **Five generation modes** — T2VA, I2VA, FL2VA, L2VA and REF2VA.
- 🔊 **Native audio generation** — Generate dialogue, environmental sounds and background music alongside your video.
- 👁️ **Live motion preview** — Watch an approximate animation develop during sampling.
- 🧠 **Local Vision Prompt Writer** — Generate editable MiniMax H3 prompts using compatible Qwen vision models.
- 🌐 **Multilingual dialogue** — Preserve spoken languages or request translations through the optional prompt writer.
- 📝 **Two prompt editors** — Choose between a traditional all-in-one prompt and separate fields with automatic formatting.
- 🖼️ **Visual reference management** — Individual numbered slots for reference images, videos and audio.
- 🎨 **Visual LoRA browser** — Browse thumbnails, combine compatible LoRAs and adjust their strengths.
- 🔍 **Enhanced latent upscaling** — Optional 2× spatial enlargement with tiled diffusion refinement.
- ⚡ **Memory optimization** — Memory-saving options, overlapping temporal windows and experimental sparse attention.
- 📦 **Integrated model downloader** — Download supported models directly from Forge Neo.
- 💻 **Hardware-aware recommendations** — Discover suggested downloads based on your available hardware.
- 💾 **Persistent model selections** — Remember your preferred models between sessions.
- 📊 **Detailed generation progress** — Follow individual generation stages, elapsed time and estimated remaining stage time.
- 🎞️ **Optional 48 FPS export** — Generate an interpolated copy while preserving the original 24 FPS video.
- 🛠️ **Integrated tooltips** — Hover over supported controls for explanations and recommended settings.
- 🔒 **Local generation** — No external generation API or additional WebUI required.

## Install

### Automatic installation

1. Disable any other MiniMax H3 extension and restart Forge Neo. Two copies can register the same loader hooks.
2. Open **Extensions → Install from URL**.
3. Paste the repository address below.

```text
https://github.com/Hyokkuda/forge-neo-minimax-h3.git
```

4. Click **Install**.
5. Completely restart Forge Neo.
6. Open the **MiniMax H3** tab and click **H3 settings**.

### Manual installation

1. Download the repository using **Code → Download ZIP**.
2. Extract the archive into Forge Neo's `extensions` directory.
3. Rename the extracted folder to `forge-neo-minimax-h3` if necessary.
4. Verify that the following file exists.

```text
Forge-Neo/extensions/forge-neo-minimax-h3/scripts/h3neo_tab.py
```

5. Completely restart Forge Neo.

### Updating

When updating manually, preserve your existing `models.local.json` file and `writer-context/` folder.

After installing an update, restart Forge Neo and hard-refresh your browser using **Ctrl + F5**.

## 🖥️ Tested configuration

| Component | Configuration |
| --- | --- |
| Operating system | Windows 11 |
| WebUI | Forge Neo 2.34 |
| Graphics card | NVIDIA GeForce RTX 3090 |
| Video memory | 24 GB |
| System memory | 64 GB |
| Python | 3.13.12 |
| PyTorch | 2.15.0+cu134 |
| Attention | SageAttention 2 |
| VAE attention | xFormers |
| Comfy-Kitchen | 0.2.43 |

This is a tested configuration. Minimum hardware requirements have yet to be established.

Generation speed and memory consumption depend on the selected models, resolution, video duration, attention implementation and upscaling settings.

See [compatibility and troubleshooting](docs/GUIDE.md#troubleshooting) before downloading large models.

## Choose models

Open **Settings → MiniMax H3**, or click the **⚙ H3 settings** button directly from the MiniMax H3 tab.

Expand **Download models** to see hardware recommendations and installation destinations. You can also select compatible models you already have installed.

Your regular image checkpoint at the top of Forge Neo can remain selected.

### Supported generation modes

| Mode | Description | Required input | Checkpoint |
| --- | --- | --- | --- |
| **T2VA** | Text to Video and Audio | Text prompt | FL2VA |
| **I2VA** | Image to Video and Audio | Opening image | FL2VA |
| **FL2VA** | First and Last Frame to Video and Audio | Opening and closing images | FL2VA |
| **L2VA** | Last Frame to Video and Audio | Closing image | FL2VA |
| **REF2VA** | Reference to Video and Audio | Reference images, videos or audio | REF2VA |

REF2VA supports up to nine images, three videos and three audio files, with a maximum of twelve combined references.

### Model locations

| Model | Recommended directory | Required |
| --- | --- | --- |
| FL2VA checkpoint | `models/Stable-diffusion/MMH3/` | Frame and text modes |
| REF2VA checkpoint | `models/Stable-diffusion/MMH3/` | Reference mode |
| H3 text encoder | `models/text_encoder/MMH3/` | Yes |
| H3 video VAE | `models/VAE/MMH3/` | Yes |
| H3 audio VAE | `models/VAE/MMH3/` | Yes |
| H3 LoRAs | `models/Lora/MMH3/` | Optional |
| Latent upscaler | `models/latent_upscale_models/MMH3/` | Optional |
| Vision prompt writer | `models/MiniMax-H3/writer/` | Optional |
| Tiny H3 preview decoder | `models/VAE-taesd/` | Optional |

These paths are relative to your configured Forge Neo model directory.

Existing subfolders such as `MMH3`, `MM H3`, `MiniMaxH3`, `MiniMax H3` and `MiniMax-H3` are supported. Compatible filenames can also be detected outside these subfolders.

Enable **Show all Forge models** if your models use unconventional names.

> [!IMPORTANT]
> The H3 text encoder and the optional Vision Prompt Writer serve different purposes. A vision language model cannot replace the required H3 text encoder.
>
> Both the video and audio VAEs are required, even when exporting a silent video.

### Saving your configuration

1. Click **Refresh model lists**.
2. Select your preferred models.
3. Configure your latent upscaling preferences.
4. Click **Check model files**.
5. Click **Remember models**.

Your selections will be restored automatically when the interface loads.

The model summary above the video controls displays the selected checkpoint, vision writer and latent upscaling configuration.

[Manual model downloads and detailed installation instructions](docs/GUIDE.md#model-files)

## First render

1. Select **I2VA** and drop an image into the opening frame.
2. Set **Target seconds** to **5**.
3. Set **Short edge** to **512**.
4. Select **All in one** or **Separate fields**.
5. Enter a prompt describing the desired animation.
6. Open **Sampling and output** and configure the sampler.
7. Leave upscaling and optional export effects disabled for your first test.
8. Click **Generate video**.

### Example prompt

```text
[Shot 1] The camera stays still. A gentle breeze lifts the edges of the paper lanterns. The nearest lantern sways gently before settling back into place. A bicycle bell rings once in the distance.
```

### Recommended starting settings

| Setting | Recommended value |
| --- | --- |
| Sampler | Res Multistep |
| Scheduler | Simple |
| CFG | 1 |
| FL2VA Turbo steps | 8 |
| REF2VA Turbo steps | 4 |
| Steps without a speed LoRA | 20 |
| Turbo strength | 1.0 |
| Video shift | 12 |
| Audio shift | 3 |
| Short edge | 512 px |
| Target duration | 5 seconds |
| Memory saver | Enabled |
| Latent upscaling | Disabled for initial testing |
| H.264 CRF | 10 |

These are starting points. Experiment with different settings to find what works best for your hardware and intended result.

> [!TIP]
> The **Target seconds** slider controls the actual video duration. Mentioning a duration in your prompt does not change the slider automatically.
>
> MiniMax H3 uses a specific frame grid. A five-second request produces 124 frames at 24 FPS, approximately 5.17 seconds.

The **Generate video** button becomes **Interrupt** while rendering.

Completed videos and their JSON generation settings are saved to Forge Neo's configured video output directory. The render status displays the actual file location.

## 🧠 Vision Prompt Writer

The optional Vision Prompt Writer allows you to describe your desired video in natural language and have a compatible local vision model prepare a structured MiniMax H3 prompt.

You can provide instructions about:

- Character appearance and identity.
- Facial expressions and body movements.
- Camera movement and composition.
- Environmental effects and lighting.
- Spoken dialogue and delivery.
- Sound effects and background music.
- Opening and closing frame transitions.

The generated draft remains editable before it replaces your video prompt.

### Spoken language

The writer attempts to preserve the original language of quoted dialogue.

For example:

```text
The woman looks directly at the viewer and says, "Are you looking for this?"
```

```text
The man opens the door, pauses and says, "Je veux une baguette."
```

You can also request a translation directly.

```text
Make her say "I love you so much" in Spanish.
```

The optional **Spoken language** field provides an additional language override.

For multilingual conversations, leave this field empty and specify the intended language for each speaker.

> [!NOTE]
> Language detection, translation and dialogue generation depend on the selected models. Review the generated draft before rendering.
>
> The writer currently analyzes still images and written directions. Describe the intended use of video and audio references manually.

[Vision Prompt Writer documentation](docs/GUIDE.md#optional-local-writer)

## 👁️ Live motion preview

Enable **Live motion preview** before generating a video to see an approximate animated preview during sampling.

Additional options are available under **Settings → MiniMax H3**.

| Option | Description |
| --- | --- |
| Fast RGB | Lightweight approximate preview without an additional model |
| Tiny H3 | Optional dedicated H3 preview decoder |
| Update interval | Controls how frequently previews are refreshed |
| Maximum frames | Controls how many frames appear in the preview loop |
| Playback FPS | Controls preview playback speed |
| Preview resolution | Controls the displayed preview size |
| WebP quality | Controls preview compression and quality |

The preview updates between sampling passes. The most recent prediction remains visible during subsequent refinement and decoding stages.

Preview quality does not determine final video quality.

An optional local preview file is also available for external applications and future bot integrations.

[Live motion preview documentation](docs/GUIDE.md#live-motion-preview)

## 🔍 Enhanced latent upscaling

MiniMax H3 supports optional learned 2× latent upscaling with additional tiled diffusion refinement.

The selected latent upscaler doubles both spatial dimensions before final video decoding.

| Base resolution | 2× latent resolution |
| --- | --- |
| 512 × 768 | 1024 × 1536 |
| 768 × 512 | 1536 × 1024 |
| 640 × 960 | 1280 × 1920 |
| 1152 × 768 | 2304 × 1536 |

### Available options

- **Enhanced Latent Upscale** — Performs an additional tiled refinement pass to recover fine details.
- **Lower VRAM for latent 2×** — Processes overlapping temporal windows during enlargement to reduce peak memory usage.
- **Memory saver** — Reduces peak sampling memory requirements.
- **Sparse attention** — Experimental optimization that can improve generation speed at the cost of potential differences in fine detail.

> [!IMPORTANT]
> Set the regular Forge frame upscaler to **None** when using the dedicated H3 latent upscaler.
>
> Enhanced refinement increases generation time and memory requirements. It remains experimental.

[Detailed upscaling and memory recommendations](docs/GUIDE.md#detail-and-motion)

## 🎞️ Optional export enhancements

The following options create a separate processed video while preserving the original 24 FPS MP4.

| Option | Description |
| --- | --- |
| **Smoother motion · 48 FPS** | Uses FFmpeg motion interpolation to estimate intermediate frames. |
| **Mild edge sharpening** | Increases local contrast around outlines and fine details. |

Motion interpolation can introduce ghosting or distortion around fast-moving objects, hands and speaking mouths. Sharpening can exaggerate grain or create visible halos.

Both options are entirely optional.

## Recreate the demo setup

The following settings were used for the Aubera demonstration shown at the beginning of this page.

| Control | Setting |
| --- | --- |
| Mode | FL2VA |
| Opening and closing images | Identical |
| Target duration | 5 seconds |
| Generated frames | 124 |
| Native frame rate | 24 FPS |
| Sampler | Res Multistep |
| Scheduler | Simple |
| Sampling steps | 8 |
| Turbo strength | 1.0 |
| Video shift | 12 |
| Audio shift | 3 |
| Short edge | 768 px |
| Base resolution | 1152 × 768 |
| Final resolution | 2304 × 1536 |
| Enhanced latent upscaling | Enabled |
| Memory saver | Enabled |
| Sparse attention | Enabled |
| Generated audio | Enabled |
| Live motion preview | Enabled |
| 48 FPS export | Enabled |
| Mild edge sharpening | Disabled |
| H.264 CRF | 10 |
| Generation time | 9 min 38 s |

<details>
<summary><b>📷 Follow the setup in five screenshots</b></summary>

### 1. Add the opening and closing frames

Select FL2VA and upload the desired reference images. For this example, the same image is used at both ends to encourage a seamless loop.

The initial view shows ten seconds. Set the duration slider to five seconds before drafting.

![Opening and closing frames](docs/demo/frames.webp)

### 2. Configure sampling and output

Select the preferred sampler, sampling steps, video shift, audio shift and memory optimization options.

Leave the Forge frame upscaler set to None when using H3 latent 2×.

![Sampling and output controls](docs/demo/sampling.webp)

### 3. Give the Vision Prompt Writer instructions

Describe the character, movement, expression, camera behavior and desired sound.

Quote the exact spoken dialogue and choose a spoken language if necessary.

![Direction and language controls](docs/demo/direction.webp)

### 4. Review the generated draft

Verify the generated description, spoken dialogue and soundscape before selecting **Use draft as video prompt**.

![English line and editable draft](docs/demo/draft.webp)

### 5. Start the generation

Enable the desired preview and export options.

The completed progress bar in this screenshot belongs to the prompt-writing process. Click **Generate video** to begin rendering.

![Ready to render with motion preview and 48 FPS copy selected](docs/demo/ready.webp)

</details>

<details>
<summary><b>🎬 View the completed render</b></summary>

![Completed FL2VA render](docs/demo/result.webp)

</details>

## 🛠️ Troubleshooting

### My models are missing from the dropdowns

Click **Refresh model lists** and enable **Show all Forge models**. Verify that your files are located in the correct model directories.

### My models are no longer selected after restarting

Click **Restore saved models** before saving your configuration again. Check that your `models.local.json` file is still present.

### The generated video looks soft or smeared

Verify that the dedicated latent upscaler is selected and Enhanced Latent Upscale is enabled. Look for the **Refining tiles** stage during generation.

Compare the original 24 FPS video against the optional 48 FPS copy to identify interpolation artifacts.

### I am running out of VRAM

- Reduce the target duration.
- Reduce the short-edge resolution.
- Enable Memory saver.
- Enable Lower VRAM for latent 2×.
- Temporarily disable latent upscaling and refinement.
- Close other GPU-intensive applications.

### The Vision Prompt Writer cannot find my model

Ensure that the complete Transformers model folder is installed under `models/MiniMax-H3/writer/` and contains its own `config.json`, processor, tokenizer and model weights.

A standalone GGUF file is not supported by the current writer implementation.

### Generation appears to be stuck

Some model-loading, sampling, refinement and decoding operations can take considerable time.

Use **Refresh progress** to check the current stage. Interruption is handled at safe processing points, so an active GPU operation may need to finish before generation stops.

### A model fails validation

Use **Check model files** to inspect the selected SafeTensors files. Compare the file size and SHA256 checksum with the original download source.

[Complete troubleshooting guide](docs/GUIDE.md#troubleshooting)

## 📚 Documentation

- [Complete user guide](docs/GUIDE.md)
- [Model downloads and installation](docs/GUIDE.md#model-files)
- [Prompt writing and LoRAs](docs/GUIDE.md#writing-and-references)
- [Live motion preview](docs/GUIDE.md#live-motion-preview)
- [Refinement and export](docs/GUIDE.md#detail-and-motion)
- [Troubleshooting](docs/GUIDE.md#troubleshooting)
- [Release notes](RELEASE.md)
- [Credits and implementation details](docs/CREDITS.md)

## 🐛 Reporting issues

This extension is currently in beta. Feedback, compatibility reports and reproducible bug reports are welcome.

When opening an issue, please include:

- Forge Neo version.
- MiniMax H3 extension version.
- Operating system.
- Graphics card and available VRAM.
- System memory.
- Python and PyTorch versions.
- Selected generation mode.
- Selected models and quantization formats.
- Resolution, duration and sampling settings.
- The generation stage where the problem occurred.
- Relevant console output.

Remove personal information, private paths and credentials before sharing logs.

[Report an issue](https://github.com/Hyokkuda/forge-neo-minimax-h3/issues)

## 🤝 Project history and acknowledgments

**Forge Neo MiniMax H3** is maintained by [Hyokkuda](https://github.com/Hyokkuda).

Special thanks to **[Haoming02](https://github.com/Haoming02)** for developing and maintaining Forge Neo, providing the foundation that makes this extension possible.

This project is a modified distribution of [eduardoabreu81/minimax-h3-forge-neo v0.15.2](https://github.com/eduardoabreu81/minimax-h3-forge-neo), which provides the original native H3 engine and much of the underlying Forge integration.

This version introduces a dedicated video generation interface, independent model management, a specialized processing runner, multilingual prompt writing, visual reference management, live motion previews, enhanced latent refinement and additional generation and export controls.

### Special thanks

- [Haoming02](https://github.com/Haoming02) — Developer and maintainer of [Forge Neo](https://github.com/Haoming02/sd-webui-forge-classic/tree/neo).
- [lllyasviel](https://github.com/lllyasviel) — Original Stable Diffusion WebUI Forge.
- [AUTOMATIC1111](https://github.com/AUTOMATIC1111) — Original Stable Diffusion WebUI.
- [MiniMax](https://github.com/MiniMax-AI/MiniMax-H3) — MiniMax H3 and its official prompting documentation.
- [eduardoabreu81](https://github.com/eduardoabreu81/minimax-h3-forge-neo) — Original native H3 backend and Forge integration.
- [DaSiWa](https://github.com/darksidewalker/ComfyUI-DaSiWa-Nodes) — Workflow references and tiled refinement design.
- [Kijai](https://github.com/kijai/ComfyUI-KJNodes) — Inspiration for live motion previews.
- [madebyollin](https://github.com/madebyollin/taehv) — Tiny autoencoder preview technology.
- [Qwen](https://github.com/QwenLM) — Vision language models.
- [Comfy-Org](https://huggingface.co/Comfy-Org/MiniMax-H3) — Model distribution and reference implementations.

Additional acknowledgments and upstream contributions are available in [CREDITS.md](docs/CREDITS.md).

## 📄 License

This project is distributed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**.

See the [LICENSE](LICENSE) file for the complete license terms.

Model weights, third-party components and external resources remain subject to their respective licenses.
