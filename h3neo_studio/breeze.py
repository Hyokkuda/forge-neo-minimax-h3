"""Local voice preview using the current Forge Python, isolated from the host's model hooks."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

RUNNER = Path(__file__).resolve().parent/'breeze_engine'/'worker.py'
REPO = 'drbaph/Breeze-TTS-2-comfyui'
AUTO = 'Auto · reuse installed model'
BUILDS = {'BF16': 'bf16', 'INT8 hybrid': 'int8-hybrid', 'INT8 ConvRot': 'int8-convrot',
          'INT8 text encoder': 'int8-text-encoder'}
COMMON = ('config.json', 'tokenizer.json', 'tokenizer_config.json',
          'audio_tokenizer/config.json', 'audio_tokenizer/model.safetensors')
DOWNLOAD = threading.Lock()


def base():
    from modules import paths_internal
    return Path(paths_internal.models_path).resolve()


def destination():
    return base()/'breezetts2'/REPO.replace('/', '_')


def roots():
    models = base()
    if os.environ.get('H3_BREEZE_DIR'):
        yield Path(os.environ['H3_BREEZE_DIR']).expanduser().resolve()
    parent = models.parent.parent
    for tree in (models, parent/'ComfyUI'/'models', parent/'CoreModels'):
        yield tree/'breezetts2'
        yield tree/'Breeze-TTS-2'


def weight(label):
    return 'Breeze-TTS-2-'+BUILDS[label]+'.safetensors'


def locate(choice):
    if choice != AUTO and choice not in BUILDS:
        raise ValueError('Choose a Breeze model.')
    for root in dict.fromkeys(roots()):
        if not root.is_dir():
            continue
        for folder in (root/REPO.replace('/','_'), root, root/'Breeze-TTS-2'):
            if not all((folder/key).is_file() for key in COMMON):
                continue
            for label in BUILDS if choice == AUTO else [choice]:
                if (folder/weight(label)).is_file():
                    return folder, weight(label), label
            if choice in (AUTO,'BF16') and ((folder/'model.safetensors').is_file() or
                    (folder/'model.safetensors.index.json').is_file()):
                return folder, '.', 'Original'
    return None


def download(choice):
    if not DOWNLOAD.acquire(False):
        yield 'A Breeze download is already in progress.'
        return
    try:
        yield 'Checking Breeze compatibility with Forge…'
        with tempfile.TemporaryDirectory() as tmp:
            launch(Path(tmp), 'check')
        found = locate(choice)
        if not found:
            selected = 'BF16' if choice == AUTO else choice
            dest = destination()
            yield f'Downloading Breeze {selected} to {dest}. See the Forge console for progress.'
            from huggingface_hub import snapshot_download
            snapshot_download(repo_id=REPO, local_dir=str(dest), token=False,
                              allow_patterns=[*COMMON, weight(selected), 'generation_config.json',
                                              'special_tokens_map.json','audio_tokenizer/*.json'])
            found = locate(choice)
        if not found:
            raise ValueError('Incomplete Breeze folder. Check the model files and retry.')
        yield f'Ready · {found[2]} · {found[0]}'
    except Exception as exc:
        yield 'Breeze · '+str(exc).split('?')[0][:500]
    finally:
        DOWNLOAD.release()


def launch(folder, action):
    env = os.environ.copy()
    env.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', PYTHONUTF8='1')
    # No prompt or recording paths in process arguments.
    try:
        result = subprocess.run([sys.executable,'-I','-X','utf8',str(RUNNER),action],
                                cwd=folder,env=env,capture_output=True,timeout=600 if action=='speak' else 90)
    except subprocess.TimeoutExpired:
        raise ValueError('Breeze timed out. Check GPU memory and retry with a shorter sample.') from None
    if result.returncode:
        lines = result.stderr.decode('utf-8','replace').strip().splitlines()
        detail = lines[-1] if lines else f'Worker stopped ({result.returncode}). Check GPU memory.'
        print('[MiniMax H3] Breeze:', '\n'.join(lines[-12:]))
        raise ValueError('Breeze · '+detail[:400])


def synthesize(source, transcript, line, instruction, ffmpeg, found):
    import numpy as np
    from backend import memory_management
    from forge_h3.media import read_audio, SAMPLE_RATE
    from forge_h3.contracts import MIN_REF_AUDIO_SECONDS, MAX_REF_AUDIO_SECONDS
    with tempfile.TemporaryDirectory(prefix="h3_voice_") as tmp:
        folder = Path(tmp)
        device = memory_management.get_torch_device()
        if device.type != 'cuda':
            raise ValueError('Choose an NVIDIA CUDA GPU in Forge to use Breeze.')
        request = dict(transcript=transcript, line=line, instruction=instruction,
                       root=str(found[0]), weights=found[1], gpu=device.index or 0)
        (folder/"request.json").write_text(json.dumps(request), encoding="utf-8")
        p = subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-i", str(source),
                            "-t", "62", "-vn", "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le",
                            str(folder/"source.wav")], capture_output=True, timeout=60)
        if p.returncode:
            raise ValueError("Could not read the sample. Try a clean WAV recording.")
        if (folder/"source.wav").stat().st_size > 61*24000*2:
            raise ValueError("Use a voice sample of 60 seconds or less.")
        memory_management.unload_all_models()
        memory_management.soft_empty_cache()
        launch(folder, "speak")
        raw = read_audio(folder/"preview.wav", ffmpeg).mean(axis=0)
    if not np.isfinite(raw).all() or not np.any(raw):
        raise ValueError("Breeze produced no usable audio. Check the sample and transcript.")
    seconds = len(raw)/SAMPLE_RATE
    note = ""
    if seconds < MIN_REF_AUDIO_SECONDS:
        raw = np.pad(raw, (0, int(MIN_REF_AUDIO_SECONDS*SAMPLE_RATE)-len(raw)))
        note = " Padded to 2 seconds with trailing silence."
    elif seconds > MAX_REF_AUDIO_SECONDS:
        note = " Too long for REF2VA. Shorten the line and try again."
    clip = (SAMPLE_RATE, (raw * 32767).astype(np.int16))
    return clip, f"Breeze {found[2]} generated {seconds:.2f} s.{note}"


def make_voice(source, transcript, line, instruction, choice=AUTO):
    if source and not (transcript or "").strip():
        return None, None, "A transcript is required in “Exact words in the sample”. Transcribe every word and use Sound examples for sounds in the recording."
    if not source or not (line or "").strip():
        return None, None, "Add a recording, its exact transcript and the new line."
    from . import runtime
    from modules import shared
    from forge_h3.media import find_ffmpeg
    try:
        found = locate(choice)
        if not found:
            return None, None, "Open Settings → MiniMax H3 → Breeze TTS 2 and click Get voice model."
        ffmpeg = find_ffmpeg(getattr(shared.opts, "h3_ffmpeg_path", ""))
        clip, message = runtime.job(synthesize, source, transcript.strip(), line.strip(),
                                    (instruction or "").strip(), ffmpeg, found)
        return clip, clip, message
    except Exception as exc:
        return None, None, str(exc)


def send(clip, *refs, target=None):
    import gradio as gr
    from modules import shared
    from forge_h3.references import collect_audios
    from forge_h3.contracts import MAX_REF_AUDIO_SECONDS
    from .visual import slots
    updates = [gr.update() for _ in range(3)]
    try:
        if clip is None:
            raise ValueError("Generate a voice preview first.")
        audio = refs[-3:]
        if None not in audio:
            raise ValueError("All three audio slots are full. Clear one to continue.")
        i = audio.index(None) if target is None else target-1
        if i not in range(3):
            raise ValueError("Choose Audio 1, 2 or 3.")
        if audio[i] is not None:
            raise ValueError(f"Audio {i+1} is occupied. Clear it first or choose a different slot.")
        candidate = list(refs)
        candidate[-3+i] = "Breeze preview"
        # Allow staging voices in any order. The render still validates consecutive numbering.
        missing = [str(j+1) for j, item in enumerate(candidate[-3:])
                   if item is None and any(x is not None for x in candidate[-3:][j+1:])]
        if target is not None:
            if sum(item is not None for item in candidate) > 12:
                raise ValueError("REF2VA allows 12 reference files in total.")
        else:
            slots("REF2VA", [None, None]+candidate)
        existing = collect_audios(audio, getattr(shared.opts, "h3_ffmpeg_path", ""))
        rate, samples = clip
        total = len(samples) + sum(a.shape[1] for a in existing)
        if total > rate * MAX_REF_AUDIO_SECONDS:
            raise ValueError(f"Audio totals {total/rate:.2f} s. Shorten the dialogue or remove a clip (15 s total).")
        updates[i] = clip
        note = f"Sent preview to Audio {i+1}. Use <Audio {i+1}> in your prompt."
        if any(v is not None for v in refs[9:12]):
            note = f"Sent preview to Audio {i+1}. Video soundtracks may shift prompt audio numbering."
        if missing:
            note = f"Sent to Audio {i+1}. Fill Audio {', '.join(missing)} before rendering to keep the numbering in order."
        return (*updates, note)
    except Exception as exc:
        return (*updates, str(exc))


from .storage import private
PREFERENCE = private('breeze.local.json')


def preferred():
    try:
        value = json.loads(PREFERENCE.read_text(encoding='utf-8'))
        if isinstance(value, str) and value in BUILDS:
            return value
    except (OSError, ValueError):
        pass
    return AUTO


def remember_voice(choice):
    if choice not in (AUTO, *BUILDS):
        return 'Choose an available Breeze model.'
    try:
        PREFERENCE.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=PREFERENCE.parent,
                                         delete=False) as tmp:
            json.dump(choice, tmp)
        os.replace(tmp.name, PREFERENCE)
    except OSError as exc:
        return f'Voice model is active for this session. Could not save it. {exc}'
    return f'Saved · {choice}. Use Get voice model to check or download the files.'


def cue_buttons():
    groups = [
        ('English · parentheses · documented', '(sigh)|(laugh)|(cough)|(clears throat)'),
        ('中文 · square brackets · documented', '[叹气]|[笑]|[咳嗽]|[清嗓子]'),
        ('Other cues · experimental', '(whisper)|(whispering)|(gasp)|(nervous chuckle)'),
        ('Laughter · experimental', '(chuckle)|(giggle)|(soft laugh)|(hearty laugh)|(burst of laughter)|(uncontrollable laughter)|(awkward chuckle)|(embarrassed giggle)|(mischievous chuckle)|(scoff)|(snicker)'),
        ('Breath and emotion · experimental', '(relieved sigh)|(frustrated sigh)|(heavy sigh)|(weary sigh)|(sharp gasp)|(startled gasp)|(sob)|(sniffle)|(whimper)|(groan)|(deep breath)|(shaky breath)|(slow exhale)'),
        ('Other sounds · experimental', '(yawn)|(sneeze)|(hiccup)|(hum)')]
    body = ['<details><summary>🎭 Sound examples · insert into <span id="h3neo_cue_target" aria-live="polite">New dialogue</span></summary>',
            '<p>Click in either text box first, then choose a sound. In the transcript, only include sounds you hear.</p>']
    for title, tags in groups:
        body.append(f'<strong>{title}</strong><div>')
        for tag in tags.split('|'):
            body.append(f'<button type="button" data-h3cue="{tag}" title="Insert {tag} at the cursor in the indicated text box">{tag}</button>')
        body.append('</div>')
    return ''.join(body)+'</details>'


NO_SAVE = '<span aria-disabled="true">↓ Save as WAV</span>'


def wav_link(clip):
    import base64
    import io
    import wave
    from datetime import datetime
    if clip is None:
        return NO_SAVE
    rate, samples = clip
    data = io.BytesIO()
    with wave.open(data, 'wb') as out:
        out.setparams((1, 2, rate, 0, 'NONE', ''))
        out.writeframes(samples.astype('<i2', copy=False).tobytes())
    name = datetime.now().strftime('Breeze-%Y%m%d-%H%M%S.wav')
    payload = base64.b64encode(data.getvalue()).decode('ascii')
    return (f'<a download="{name}" href="data:audio/wav;base64,{payload}" '
            'title="Save the generated preview as a WAV file">↓ Save as WAV</a>')


def preview_voice(sample, transcript, line, delivery, choice):
    audio, clip, note = make_voice(sample, transcript, line, delivery, choice)
    return audio, clip, note, wav_link(clip)


def target_slot(number):
    def transfer(clip, *refs):
        return send(clip, *refs, target=number)
    transfer.__name__ = f'send_audio_{number}'
    return transfer
