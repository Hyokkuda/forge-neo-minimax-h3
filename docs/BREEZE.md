# Breeze TTS 2 in REF2VA

**Experimental in v0.1.26.** Breeze runs locally with Forge's Python in a short-lived process. It exits after each preview so H3 can use the GPU. It needs no WSL, separate environment, server or ComfyUI installation. You can still upload audio directly.

## First use

1. Extract the update into Forge's `extensions` directory, merging the existing `forge-neo-minimax-h3` folder. Restart Forge and refresh your browser. If you installed 0.1.22, its old Setup-Breeze.cmd and tools/breeze_runner.py are unused. Skip them.
2. Open **Settings → MiniMax H3 → Breeze TTS 2**. Your model choice saves automatically in `breeze.local.json`. Leave **Voice model** on **Auto**. Click **Get voice model** once. It checks CUDA and Python imports and searches for an installed copy. If needed it downloads BF16 plus its tokenizer (about 7.7 GB). Watch the Forge console for progress. You can go straight to **Generate voice** if you already have the files.
3. Go to **MiniMax H3 → REF2VA → Audio → Breeze TTS 2**. Use a clean sample from one speaker, 60 seconds or less. Short samples are easier to transcribe. Fill in both text boxes. Leave **Voice direction** blank for a straightforward clone.

## Already have the files?

The default download folder is `models/breezetts2/drbaph_Breeze-TTS-2-comfyui/` in Forge. Auto checks the Forge model folder, then a sibling `ComfyUI/models` and `CoreModels`. It looks for `breezetts2` or `Breeze-TTS-2` in each. For a custom location, set the optional environment variable `H3_BREEZE_DIR` to the folder containing the checkpoint, tokenizer and `audio_tokenizer` subfolder before starting Forge. This folder is searched first. Downloads always go to Forge.

Auto prefers BF16 in the first matching folder. You can choose INT8 hybrid, INT8 ConvRot or INT8 text encoder explicitly. Those builds require compatible comfy-kitchen INT8 kernels. If an INT8 kernel fails, try BF16. Original local sharded folders are recognized when the tokenizer and codec are present. The downloader uses [drbaph's converted models](https://huggingface.co/drbaph/Breeze-TTS-2-comfyui) and only requests the selected weights and shared components.

## Try a line

1. Upload a short, clean recording of one consenting speaker. A quiet room makes this easier. **Exact words in the sample** is required. For best accuracy, transcribe every word and use **Sound examples** for sounds at the point you hear them.
2. In **New dialogue**, write what you want them to say in English or Chinese. Try “I thought you were going to be here an hour ago.” For **Voice direction**, try “Quietly amused, with a pause before the last word.”
3. Click **Generate voice**. Forge unloads managed models to free VRAM. Breeze runs once and exits. Expect a model load on each preview. You can listen and adjust the wording before sending. Generate again after making changes.
4. Click **Save as WAV** to keep a copy. Browsers without a file picker use their normal download settings. Click **Send to Audio 1**, **2** or **3** to copy the preview to that slot. Clear an occupied slot first. You can add voices in any order, then fill gaps before rendering.
5. Add an image to Picture 1. With the preview in Audio 1 and no video references, try this prompt.

```text
[Shot 1] The person in <Picture 1> glances at the clock, raises one eyebrow and says, <d>[English] I thought you were going to be here an hour ago.</d> Match the voice and pacing of <Audio 1>. The camera stays still.
```

6. Set the target duration long enough for the line, leave **Include generated audio** checked and render using your REF2VA checkpoint. H3 synthesizes its own audio. The voice, timing and wording can vary. Keep the preview WAV if you need the exact recording for editing.

## Sounds and delivery

Click in **Exact words in the sample** or **New dialogue**, then choose a cue from **Sound examples**. The heading shows which box will receive it. Breeze receives the exact punctuation you typed. The [model card](https://huggingface.co/BreezeBlue/Breeze-TTS-2) gives English examples `(laugh)`, `(sigh)`, `(cough)` and `(clears throat)`, with `[笑]`, `[叹气]`, `[咳嗽]` and `[清嗓子]` for Chinese. These are examples, not a complete vocabulary.

For a subtler sound, try `(chuckle)`. This extra cue is experimental and some voices may skip it or read it aloud.

**Voice direction** controls the whole line. For *Are you asleep?* try *Whisper softly throughout, with a tiny pause before the question.* Leave this field empty to follow the sample. Clear any existing direction before closing the section if you want to turn it off. Regenerate after editing.

## If something goes wrong

- Each audio slot accepts 2–15 seconds. All audio slots share 15 seconds. Short previews get silence at the end. For longer ones, shorten the dialogue and regenerate. There are three audio slots and 12 references total. Fill each row from 1 without gaps.
- A video with a soundtrack can change audio numbering. For a first test, stick with one picture and one audio clip.

- Voice generation uses Forge's NVIDIA CUDA device, PyTorch, Transformers, NumPy, safetensors and FFmpeg. The download uses huggingface_hub. Accelerate reduces RAM usage if installed. The extension leaves installed packages alone. If the compatibility check fails, include the error and Forge package versions in your issue. Avoid upgrading Forge packages blindly.
- Model files stay on disk. The sample and preview use a temporary local folder. Gradio may cache the files. The voice worker runs offline. If the GPU runs out of memory, close GPU-heavy programs and try the smaller hybrid build.

## Credits and usage

Adapted from [Saganaki22's ComfyUI-Breeze-TTS-2 v1.4.8](https://github.com/Saganaki22/ComfyUI-Breeze-TTS-2), including code from [BreezeBlue](https://github.com/breezeblue-ai/breeze-tts) and [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS). See [code license](../h3neo_studio/breeze_engine/LICENSE) and [implementation credits](CREDITS.md). Use voices you have permission to use. [BreezeBlue's model license](https://huggingface.co/BreezeBlue/Breeze-TTS-2/blob/main/LICENSE) restricts weights and self-hosted outputs to research and non-commercial use.

Testing used simulated model downloads and inference plus real audio conversion. Windows, model compatibility and CUDA synthesis still need a hardware test.
