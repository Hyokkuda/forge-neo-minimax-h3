# Forge Neo MiniMax H3

I wanted to drop a picture into [Forge Neo](https://github.com/Haoming02/sd-webui-forge-classic/tree/neo), tell the character what to say, and get a video back. Preferably without opening another WebUI to make her say five words. XD

So, here’s **MiniMax H3**! You get a video tab right beside your usual Forge tabs. You can start with text, animate a picture, pick the first and last frames, or mix pictures, videos, and audio. H3 also generates voices, background sounds, and music locally.

**You don’t need ComfyUI for MiniMax H3 anymore!**

**[v0.4.1-beta](https://github.com/Hyokkuda/forge-neo-minimax-h3/releases)** · [Install](#install) · [Choose models](#choose-models) · [First render](#first-render) · [User guide](docs/GUIDE.md) · [Release notes](RELEASE.md)

### What’s new since v0.2.0-beta?

**0.4.1** · Video Info can now read older H3 MP4s that stored the settings at the end of the prompt. Drop the MP4 into **Video** as usual. If the settings were saved separately, choose **Legacy JSON**.

**One render, one MP4.** Pick 48 FPS and you’ll get the 48 FPS video. Leave it off and you’ll get 24 FPS. Sharpening and frame upscaling go into that same file.

**Video Info** now works a lot like PNG Info. Play your clip on the left, check the prompt and settings on the right, then copy the seed or send the shot back to **MiniMax H3**. You’ll still need your models and reference files.

**Still on Beta 2?** You can go straight to v0.4.1-beta. Keep your existing extension folder for the first launch so H3 can import your saved selections. See [Saved models](docs/GUIDE.md#saved-models).

**Sharing a clip?** Anyone who gets the original file can read its embedded prompt. Turn off **Video export → Embed prompt and settings in MP4** before rendering to leave those details out.

[See Video Info](#video-info) · [Video Info guide](docs/GUIDE.md#video-info) · [Release notes](RELEASE.md) · [GitHub Releases](https://github.com/Hyokkuda/forge-neo-minimax-h3/releases)

## 🎬 Wanna see how it works?

| Video | Mode | What to watch for | Clip length |
| --- | --- | --- | --- |
| [Aubera](#aubera--fl2va) | **FL2VA** · First and last frames | I used the same picture twice. See if you can spot where the loop starts over. :P | 25 sec demo with a 5 sec render |
| [Flirty Chi-Chi](#flirty-chi-chi--ref2va) | **REF2VA** · Reference media | Watch Chi-Chi’s expressions with the sound on! | 17.7 sec |
| [Breeze TTS 2](#breeze-tts-2) | **REF2VA** · Voice cloning | Hear the sample and the new line in Forge. | 15.4 sec |

### Aubera · FL2VA

https://github.com/user-attachments/assets/0955dda2-4707-490b-9cbf-59eeec150c62

Turn the sound on for the last five seconds. That’s Aubera asking, “Are you looking for this?” I used the same picture twice so she’d end up back in her original pose. Watch her expression just after she says it. :P

I sped up the generation part because I figured nobody wanted to sit here with me for **9 minutes and 38 seconds**. The whole demo is 25 seconds, and the finished clip plays at normal speed.

On my **RTX 3090 with 24 GB of VRAM**, a similar five-second clip usually takes **5–6 minutes**, including enhanced latent upscaling and 48 FPS interpolation. I was recording my screen during this one. Your results will depend on your hardware, models, resolution, and whatever else is keeping your GPU busy.

📷 [View the full interface screenshot](docs/demo/result.webp)

### Flirty Chi-Chi · REF2VA

https://github.com/user-attachments/assets/8acb4a21-811c-44cd-a4aa-6ccbe0eb0b64

This time I went with **REF2VA**. You can give H3 pictures, video clips, or audio to guide the scene. And yeah, I had a little fun with this one. XD

### Breeze TTS 2

https://github.com/user-attachments/assets/66aa0e63-bb0f-4dd2-9e87-08b5eb0d72bc

Ever get the voice just right and then realize you want to change the line? Yeah, me too. XD

Open **REF2VA → Audio → Breeze TTS 2** and upload a clean recording of one speaker you have permission to use. The **Exact words in the sample** field is required. For best accuracy, type every word you hear. If the speaker laughs halfway through, put your cursor right there and pick `(laugh)` from **Sound examples**.

In **New dialogue**, type what you want the voice to say this time. The sound buttons work in both boxes. Check the name beside **Sound examples** to see where the next cue will land.

Click **Generate voice**, listen, then **Save as WAV** or send it straight to **Audio 1, 2 or 3**. [Model setup and sound cues](docs/BREEZE.md)

### Video Info

Ever find an old render and wonder which seed you used? Drop the MP4 into **Video Info**. You can copy the prompt or seed, or click **Send to MiniMax H3** to reuse the settings. Just remember to add your reference files again. :P

[![Video Info showing the Tellos clip on the left and its prompt, soundscape, music and FL2VA settings on the right](docs/demo/Video-Info.webp)](docs/demo/Video-Info.webp)

[Open the full-size screenshot](docs/demo/Video-Info.webp) · [Video Info guide](docs/GUIDE.md#video-info)

Why two frame rates? H3 generated this clip at **24 FPS**. I turned on **Smoother motion**, so the finished MP4 plays at **48 FPS**. Both numbers describe the same video.

## ✨ A few things I really wanted in here

- **Which model do I even download?** The extension checks your GPU, VRAM, and system RAM locally, then suggests a setup and narrows down the download list. No need to rack your brain over which version of Qwen to try first. :P
- **Thumbnails.** I have over a thousand LoRAs. If you think I remember what they all look like by filename… lol. Open **Extra LoRAs** to browse, combine compatible H3 LoRAs, and adjust each strength. You can also copy LoRA tags from txt2img or img2img.
- **Numbered references.** Drop files in one at a time to see which picture, video, or sound matches each number in your prompt.
- **[Breeze TTS 2](docs/BREEZE.md) · experimental.** Got a recording of your own voice? Grab a voice model under **Settings → MiniMax H3 → Breeze TTS 2**, then head to **REF2VA → Audio**. Type what you said in the recording, then what you want to say this time. Try a little `(laugh)` in the middle. Save the WAV or send the preview to Audio 1, 2, or 3. No juggling WAV files. :P
- **A local prompt writer.** Give Qwen a picture and a few directions. You get an editable draft, and you decide whether to use it.
- **A preview while you wait.** Watch the motion develop and see what stage you’re at, how long it’s been running, and an estimate for the current stage.
- **Settings that stick.** Pick your models once and click **Remember models**. The video tab shows which checkpoint, writer, and upscale setting you’ve got selected.
- **Help right where you need it.** Hover over the controls for tips. I had to ask what “Mild edge sharpening” did too. XD

## Install

Already tried another MiniMax H3 extension? Disable it and restart Forge Neo first. Two copies can try to hook into the same loader.

### Through Forge Neo

1. Open **Extensions → Install from URL**.
2. Paste this address and click **Install**.

   ```text
   https://github.com/Hyokkuda/forge-neo-minimax-h3.git
   ```

3. Fully restart Forge Neo, open **MiniMax H3**, and click **H3 settings**.

### Doing it manually?

Grab the ZIP from **Code → Download ZIP**. Extract it into Forge Neo’s `extensions` folder and rename the extracted folder to `forge-neo-minimax-h3` if needed.

Check that you haven’t accidentally ended up with a folder inside another folder. You should be able to find this file.

```text
Forge-Neo/extensions/forge-neo-minimax-h3/scripts/h3neo_tab.py
```

Restart Forge Neo and you’re good to go.

### Updating

Close Forge Neo and back up the old extension. Merge the new files into the existing folder, restart Forge and press **Ctrl + F5**. Check **Settings → MiniMax H3 → Restore saved models** before saving. H3 imports your previous profile, Breeze choice, GGUF links, writer presets and context into `minimax-h3/` beside Forge’s `extensions/` folder. Keep `tools/h3-runtime/` in the extension to avoid downloading the GGUF runtime again.

## 🖥️ What I'm running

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

I haven’t figured out the minimum specs yet. If you’re running this on a different card, I’d love to hear how it went. Please include the resolution and clip length, since those make a pretty big difference. Attention settings, models, and upscaling also affect speed and memory use.

[Check compatibility and troubleshooting before downloading the big files](docs/GUIDE.md#troubleshooting)

## Choose models

Click **⚙ H3 settings** on the video tab or go to **Settings → MiniMax H3**. You can leave your regular image checkpoint selected at the top of Forge.

### Let the extension do the guessing

Check **Local hardware and suggested starting point** near the top of the page. On my 24 GB RTX 3090 with 64 GB of RAM, it suggests an INT8 checkpoint, the INT4 ConvRot text encoder, and a 512 px short edge with **Memory saver** on. If I want help writing prompts, it suggests Qwen3-VL 4B Instruct.

The suggestions use your **total** memory. If you’ve got a game running in the background, good luck with that. :P Use **↻ Rescan hardware** to refresh the suggestions after a hardware change. Feeling brave? Tick **Show all downloads** to see larger and experimental models too. XD

### Download models right inside Forge

Already have the files? Skip straight to the dropdowns below **Download models**. Otherwise, here’s how to grab them from Hugging Face without leaving Forge.

1. Expand **Download models** and pick a file under **Model to download**. That empty box in the screenshot is normal. You get to choose what to download.
2. Check **Source and destination** to see where the file comes from and where it’ll land on your PC. Some files are over **20 GB** each, so you might wanna check your free space first. lol
3. Click **Download**. Existing files stay untouched. Use **Check download** to refresh the status or **Stop** to cancel the download.
4. Once it’s done, click **↻ Refresh model lists** and select the file below. Click **📁 Folder** beside it to open its location.

[![MiniMax H3 settings with Download models expanded above the installed model dropdowns and Folder buttons](docs/demo/download-models.webp)](docs/demo/download-models.webp)

Click the screenshot to zoom in. Those E: drive paths are mine. Yours will depend on where you keep your Forge models.

### Which mode do I want?

| Mode | Description | Required input | Checkpoint |
| --- | --- | --- | --- |
| **T2VA** | Text to Video and Audio | Text prompt | FL2VA |
| **I2VA** | Image to Video and Audio | Opening image | FL2VA |
| **FL2VA** | First and Last Frame to Video and Audio | Opening and closing images | FL2VA |
| **L2VA** | Last Frame to Video and Audio | Closing image | FL2VA |
| **REF2VA** | Reference to Video and Audio | Reference images, videos or audio | REF2VA |

For **REF2VA**, you can use up to **9 images, 3 videos, and 3 audio files** (**12 files total**). For example, 8 pictures, 2 videos and 2 sounds will fit. Start at slot 1 for each type and fill the slots in order.

### Where do the files go?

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

These paths use your Forge model location. You don’t have to copy my folder names. I actually have some in `MINIMAX H3` and others in `MMH3`. Spaces, hyphens, and capitalization are fine. `MM H3`, `MiniMaxH3`, `MiniMax H3` and `MiniMax-H3` all work.

A recognizable H3 filename can work outside those subfolders too. If you renamed everything and a file is missing, try **Show all Forge models**.

> [!IMPORTANT]
> You’ll see Qwen mentioned twice. The **H3 text encoder** is required for generation. The **Vision Prompt Writer** is optional and helps you write prompts. You can skip the writer entirely.
>
> You’ll need **both VAEs**, even for a silent video.

### Save yourself a few clicks next time

1. Click **Refresh model lists**.
2. Pick your models. If you use the H3 latent upscaler, set **Enhanced Latent Upscale** and **Lower VRAM for latent 2×** directly below it.
3. Click **Check model files**, then **Remember models**.

H3 reloads those choices when the interface opens. Check the little summary above the video controls before starting a render.

[Manual model downloads and detailed installation instructions](docs/GUIDE.md#model-files)

## First render

Let’s make sure everything works before asking your GPU for a ten-second masterpiece. :P

1. Pick **I2VA** and drop a picture into **Opening frame**.
2. Set **Target seconds** to **5** and **Short edge** to **512**.
3. Pick **All in one** to type everything in one box. Prefer separate boxes for the action, sound, and music? Choose **Separate fields**, and H3 fills in the headings for you.
4. Describe what should move. If you’ve got a picture of paper lanterns, try the prompt below.
5. Open **Sampling and output** and check the settings in the table. Leave upscaling and export effects off for the first run.
6. Click **Generate video**.

```text
[Shot 1] The camera stays still. A gentle breeze lifts the edges of the paper lanterns. The nearest lantern sways gently before settling back into place. A bicycle bell rings once in the distance.
```

### Settings I'd start with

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

> [!TIP]
> Double-check **Target seconds**. I wrote “five seconds” in my prompt, left the slider at ten, and had to hit **Interrupt**. Whoops. XD
>
> H3 works in groups of frames. With the slider at 5, you’ll get 124 frames at 24 FPS, or about 5.17 seconds.

**Generate video** turns into **Interrupt** while it’s working. When you’re done, check **Render status** for the exact path. Forge saves an MP4 in its video output folder. By default, that MP4 carries its own generation settings.

## 🧠 Vision Prompt Writer

On days when I’m too lazy to write the whole prompt, I put something like this in **Direction**.

```text
The woman looks directly at the viewer and says, "Are you looking for this?"
```

You can add how she looks, how she delivers the line, what moves in the background, where the camera goes, and how the shot ends. Mention any sound effects or music you want.

Click **Write draft**. Read the draft, edit anything that sounds weird, then click **Use draft as video prompt** when you’re happy with it.

### What if I want her to speak another language?

Leave **Spoken language** blank to let the writer follow each quote. You can write your directions in English and still have someone speak French.

```text
The man opens the door, pauses, and says, "Je veux une baguette."
```

Want the writer to translate the line? Just ask.

```text
Make her say "I love you so much" in Spanish.
```

You can also set **Spoken language** to translate ordinary quoted lines. To preserve a pronunciation spelling, type a complete tag such as `<d>[English] My name is Tellos.</d>`. The draft keeps that line exactly as typed, even with a language override. For a conversation in multiple languages, leave it blank and specify who says what.

> [!NOTE]
> Check the dialogue before rendering, especially short lines. The writer can get the language or translation wrong, and H3 can still pronounce things differently.
>
> The writer sees still images and your written directions. If you’re using a video or audio reference, tell it how you want that file used.

[More about the Vision Prompt Writer](docs/GUIDE.md#optional-local-writer)

## 👁️ Live motion preview

Want to know if the character is moving yet? Turn on **Live motion preview** before you click **Generate video**. You’ll get a little silent loop that updates between sampling passes.

You can tweak these under **Settings → MiniMax H3**.

| Option | Description |
| --- | --- |
| Fast RGB | Lightweight approximate preview without an additional model |
| Tiny H3 | Optional dedicated H3 preview decoder |
| Update interval | Controls how frequently previews are refreshed |
| Maximum frames | Controls how many frames appear in the preview loop |
| Playback FPS | Controls preview playback speed |
| Preview resolution | Controls the displayed preview size |
| WebP quality | Controls preview compression and quality |

If the preview looks fuzzy, don’t panic. It’s a quick approximation. The last preview stays on screen while H3 refines and decodes the video, so it can sit there for a while even when everything’s working.

There’s also an optional local preview file if you want to hook it up to another app or, say, a Discord bot someday. 👀

[Live motion preview settings](docs/GUIDE.md#live-motion-preview)

## 🔍 Enhanced latent upscaling

This is the part I’d try next if your first video came out a little soft. Pick the H3 2× latent upscaler to double the width and height before H3 decodes the video.

| Base resolution | 2× latent resolution |
| --- | --- |
| 512 × 768 | 1024 × 1536 |
| 768 × 512 | 1536 × 1024 |
| 640 × 960 | 1280 × 1920 |
| 1152 × 768 | 2304 × 1536 |

**Enhanced Latent Upscale** adds another pass that works on smaller, overlapping sections of the video to bring out fine details. You’ll see **Refining tiles** in the progress bar when it kicks in. It’s experimental and takes extra time and memory.

A few other options worth knowing about if you’re getting close to your VRAM limit…

- **Lower VRAM for latent 2×** enlarges the clip in overlapping chunks of time.
- **Memory saver** reduces peak memory use during sampling.
- **Sparse attention** can speed things up, though fine details may change. It’s experimental. Try the same seed with it on and off to see if you notice a difference.

> [!IMPORTANT]
> Set **Forge frame upscaler** to **None** when using the H3 latent upscaler. Pick one upscaler at a time.

[More on upscaling and memory use](docs/GUIDE.md#detail-and-motion)

## 🎞️ What do the export options do?

Open **Video export** below the result. **H.264 quality · CRF** applies to every MP4. Try 10 for high detail or 16–18 for smaller files. You can also switch off embedded details here.

You get **one MP4** with your chosen effects. Existing videos stay untouched.

- **Smoother motion · 48 FPS** uses FFmpeg to estimate the frames in between. Look closely at hands and lips when someone talks. If they look smeared, try another render at 24 FPS with the same seed.
- **Mild edge sharpening** adds contrast along outlines. It can help with slightly soft edges, but it can also make grain more obvious or leave a bright line around things.

## Recreate Aubera’s FL2VA setup

I used the same picture of Aubera in both slots. The idea was to let her deliver the line, give you a little smile, and settle back into the pose she started in.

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
| Typical time on my setup | 5–6 min |
| Time while recording | 9 min 38 s |

<details>
<summary><b>📷 Show me where you clicked</b></summary>

### 1. Drop in the pictures

Choose **FL2VA** and add the opening and closing frames. See that slider sitting at 10? Change it to 5 before you write the draft. 😅

![Opening and closing frames](docs/demo/frames.webp)

### 2. Check the sampler

Here’s where I set the steps, Turbo strength, video and audio shifts, and memory options. **Forge frame upscaler** stays at **None** because I’m using latent 2×.

![Sampling and output controls](docs/demo/sampling.webp)

### 3. Tell Qwen what should happen

I gave it the character details, the expression I wanted, and the exact line in quotes. I also picked English for this one.

![Direction and language controls](docs/demo/direction.webp)

### 4. Read the draft

I always check that the line made it into the draft before clicking **Use draft as video prompt**. Waiting six minutes to find out she forgot to say anything is a bit embarrassing. XD

![English line and editable draft](docs/demo/draft.webp)

### 5. Hit Generate video

That green bar at 100%? The writer finished its job. We still have to click **Generate video** to make the actual video.

![Ready to render with motion preview and 48 FPS selected](docs/demo/ready.webp)

</details>

<details>
<summary><b>🎬 Here's how it turned out</b></summary>

![Completed FL2VA render](docs/demo/result.webp)

</details>

## 🛠️ Troubleshooting

### Where did my models go?

Try **Refresh model lists**, then **Show all Forge models**. Check the folders above if they’re still missing.

### Everything went blank after a restart

Click **Restore saved models** before you save anything else. Check for `minimax-h3/models.local.json` in the Forge folder. [Restoring a backup](docs/GUIDE.md#saved-models)

### Why does it get blurry when she talks?

Turn off **Smoother motion** and try a 24 FPS render at the same seed. If that still looks soft, check that you’ve selected the H3 latent upscaler, enabled **Enhanced Latent Upscale**, and seen **Refining tiles** during the render.

### I'm out of VRAM

Try a shorter clip at a smaller short edge. Turn on **Memory saver** and close anything else using the GPU. Try a run without upscaling or refinement. When you bring upscaling back, enable **Lower VRAM for latent 2×**.

### Qwen isn't showing up

Put the complete Transformers model in its own folder under `models/MiniMax-H3/writer/`. Open that folder and look for `config.json`, the processor, tokenizer, and weights. For GGUF, keep the model, all shards and matching mmproj together in a writer subfolder. Refresh the list and select the writer. On Windows x64, **Write draft** downloads and checks the local runtime on first use. [GGUF setup and presets](docs/GUIDE.md#gguf-writers)

### Is it stuck?

Click **Refresh progress**. If the console moves but the timer stays at zero, verify that `javascript/h3neo_progress.js` exists, restart Forge and press **Ctrl + F5**. Loading models and decoding a video can take a while. If you hit **Interrupt**, give Forge a chance to finish the current operation. It can’t always stop immediately.

### A model failed validation

Click **Check model files** and see which file failed. Compare its size and SHA256 checksum with the original download before replacing anything.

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

## 🐛 Found a bug?

It’s still a beta. If something breaks, please [open an issue](https://github.com/Hyokkuda/forge-neo-minimax-h3/issues) and tell me what you clicked just before it happened. If you can reproduce it twice, even better!

A few things that help me reproduce it…

- Your Forge Neo and extension versions, operating system, Python and PyTorch versions.
- Your graphics card, VRAM, and system RAM.
- The mode, models, quantization, resolution, duration, and sampling settings you used.
- Where it stopped and the relevant console output, including the traceback if there is one.

Please remove private paths, personal info, and credentials before posting.

## 🤝 How this came about

I’m [Hyokkuda](https://github.com/Hyokkuda), and I maintain this version. Huge thanks to **[Haoming02](https://github.com/Haoming02)** for developing and maintaining [Forge Neo](https://github.com/Haoming02/sd-webui-forge-classic/tree/neo). It’s where I spend most of my time generating images, so naturally I wanted to make my videos here too. :P

This project is a modified distribution of [eduardoabreu81/minimax-h3-forge-neo v0.15.2](https://github.com/eduardoabreu81/minimax-h3-forge-neo). Eduardo’s project provides the native H3 engine and much of the underlying Forge integration.

I wanted a dedicated video tab with its own model choices and processing runner. Then came the prompt writer, visual reference slots, previews, tiled refinement, and export controls. Somewhere along the way, “I just want to animate a picture” got a little out of hand. lol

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

Model weights, third-party components, and external resources remain subject to their respective licenses.
