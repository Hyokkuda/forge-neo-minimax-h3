"""Dedicated native Forge tab. No always-on txt2img or img2img UI."""
import json
from html import escape
import secrets
import tempfile
import os
import sys
import traceback
from pathlib import Path
import gradio as gr
from modules import script_callbacks,shared

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))

from forge_h3 import upscale
from forge_h3.native import compat
from h3neo_studio import core,preferences,visual,runtime,writer,latent,editor,downloads,catalog as sources
from h3neo_studio.meter import meter
from h3neo_studio import preview,breeze,profiles,__version__

from h3neo_studio import storage,info_panel
PROFILE=storage.private('models.local.json')
ERROR=''
try:
    problems=compat.check()
    if problems:
        ERROR=compat.report(problems)
    else:
        from forge_h3.native import patches
        patches.apply()
except Exception as e:
    ERROR='H3 backend unavailable • '+str(e)
    traceback.print_exc()


def read_settings():
    saved=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    flags=None
    if isinstance(saved,dict):
        flags=[saved.get('enhance'),saved.get('low')]
        if not all(isinstance(x,bool) for x in flags):
            raise ValueError('Invalid latent settings.')
        saved=saved.get('models')
    if not isinstance(saved,list) or len(saved) not in (8,9) or any(
            v is not None and not isinstance(v,str) for v in saved):
        raise ValueError('Invalid H3 profile. Expected eight or nine model selections.')
    return (saved if len(saved)==9 else saved+[core.OFF]),flags


def read_profile():
    return read_settings()[0]


def selected_models(mode,frame,ref,writer_name,latent_name,enhance):
    family='REF2VA' if mode=='REF2VA' else 'FL2VA'
    def item(label,name):
        name=name or 'Select a model'
        short=name.replace(chr(92),'/').split('/')[-1].replace('.safetensors','')
        return f'<span title="{escape(name)}"><b>{label}</b> {escape(short)}</span>'
    detail='Off' if not latent_name or latent_name==core.OFF else ('2× + refinement' if enhance else '2× only · refinement off')
    return '<small style="overflow-wrap:anywhere">'+' · '.join((
        f'H3 v{__version__}',
        item(family,ref if mode=='REF2VA' else frame),
        item('Vision writer',writer_name or core.OFF),item('Latent',detail)))+'</small>'


def defaults():
    try:
        return read_profile()
    except FileNotFoundError:
        pass
    except (OSError,ValueError) as exc:
        print('[MiniMax H3] Cannot read saved models:',exc)
    return [None]*8+[core.OFF]


TIPS=['For T2VA, I2VA, FL2VA and L2VA.','For multiple image, video or audio references.','Required for generation. The local writer is separate.','Decodes the video frames.','Select even for silent exports.','Optional speed LoRA. Use 8 steps with FL2VA Turbo.','Optional speed LoRA. Use 4 steps with REF2VA Turbo.','Optional. Choose a Transformers folder or GGUF with matching mmproj.','Optional. Doubles width and height. Leave Forge frame upscaler off.']

def refresh(show_all,*current):
    try:
        current=[item or old for item,old in zip(current,defaults())]
        result=core.choices(runtime.inventory(True,current,show_all)[0],current)
        updates=[gr.update(choices=c,value=v,info=TIPS[i]+" • "+sources.location(i,v)) for i,(c,v) in enumerate(result)]
        return updates+['Refreshed all H3 model lists, including the latent upscaler.']
    except Exception as e:
        return [gr.update() for _ in current]+[str(e)]


def save(*values):
    tmp=None
    try:
        flags=None
        payload=values
        if len(values)==11:
            values,flags=values[:9],list(values[9:])
            payload=dict(models=values,enhance=flags[0],low=flags[1])
        if len(values) not in (8,9):
            raise ValueError('Unexpected number of H3 fields.')
        PROFILE.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=PROFILE.parent,delete=False) as f:
            tmp=Path(f.name)
            json.dump(payload,f,indent=2,ensure_ascii=False)
        os.replace(tmp,PROFILE)
        actual,settings=read_settings()
        if actual[:len(values)]!=list(values) or flags!=settings:
            raise ValueError('The saved selections did not match. Please retry.')
        return 'Saved and verified H3 model selections. Writer • '+str(values[7] or core.OFF)+(f' · Refinement {flags[0]} · Lower VRAM {flags[1]}' if flags else '')
    except (OSError,ValueError) as exc:
        return 'Could not save H3 selections • '+str(exc)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def restore(show_all):
    # Read again after Forge has applied its own UI defaults and built its indexes.
    try:
        saved,flags=read_settings()
        groups=runtime.inventory(saved=saved,show_all=show_all)[0]
        updates=[]
        missing=[]
        for i,(choices,value) in enumerate(core.choices(groups,saved)):
            if saved[i] and storage.resolve_name(saved[i],choices) is None:
                missing.append(core.LABELS[i]+' • '+saved[i])
                value=core.OFF if i>=5 else None
            updates.append(gr.update(choices=choices,value=value,interactive=True,
                                     info=TIPS[i]+' • '+sources.location(i,value)))
        status='Restored saved H3 models.'
        if missing:
            status+=' Missing from the current list. Refresh model lists and restore again.\n'+'\n'.join(missing)
        print('[MiniMax H3]',status)
        if flags is None:
            status+=' Previous profile has no latent options. Check refinement and lower VRAM, then remember models.'
            updates.extend([gr.update(),gr.update()])
        else:
            updates.extend(gr.update(value=x) for x in flags)
        return updates+[status]
    except FileNotFoundError:
        status='No saved profile yet. Choose models and click Remember models.'
    except Exception as exc:
        status='Could not restore H3 selections • '+str(exc)
        print('[MiniMax H3]',status)
    return [gr.update() for _ in range(11)]+[status]


def check(mode,*models):
    if ERROR:
        return ERROR
    try:
        info,paths,lora=runtime.resolve(mode,models)
        selected=latent.resolve(models[8])
        from forge_h3.media import find_ffmpeg
        ffmpeg=find_ffmpeg(getattr(shared.opts,'h3_ffmpeg_path',''))
        return f'Encoder • {Path(paths[0]).name}\nModel headers and SafeTensors sizes checked • {info.title}\nLoRA • {lora}\nFFmpeg • {ffmpeg}\n3D latent • {selected or core.OFF}'
    except Exception as e:
        return str(e)


def write(mode,seconds,direction,model,spoken_language,*inputs):
    try:
        inputs=visual.slots(mode,inputs)
    except ValueError as exc:
        return '',str(exc)
    result,status=runtime.job(writer.draft,mode,seconds,direction,model,inputs,spoken_language)
    return result or "",status


def export_notice(enabled):
    return ('MP4 · Prompt and settings visible in **Video Info**. Change in **Video export**.'
            if enabled else 'MP4 · No generation details embedded.')


def begin_video():
    return (secrets.token_hex(16),gr.update(visible=False),
            gr.update(visible=True,interactive=True,value='Interrupt'))


def stop_video(ticket):
    runtime.interrupt(ticket)
    return gr.update(value='Stopping…',interactive=False)


def end_video(ticket):
    runtime.release(ticket)
    return (None,gr.update(visible=True,interactive=not ERROR),
            gr.update(visible=False,interactive=True,value='Interrupt'))


def generate(*args):
    embed,enabled,ticket=args[-3:]
    args=args[:-3]
    if ERROR:
        return gr.update(),ERROR
    args=list(args)
    try:
        media=visual.slots(args[0],args[16:33])
    except ValueError as exc:
        return gr.update(),str(exc)
    style,*parts=args[49:]
    if style==editor.SPLIT:
        try:
            args[1]=editor.compose(args[0],parts)
            args[12]=True
        except ValueError as exc:
            return gr.update(),str(exc)
    path,status=runtime.job(runtime.render,*args[:16],media,tuple(args[33:42]),*args[42:49],embed,ticket=ticket,live_preview=enabled)
    return path or gr.update(),status


def change_mode(mode):
    idx=core.MODES.index(mode)
    return [gr.update(visible=i in core.VISIBLE[idx]) for i in range(2)]+[
        gr.update(visible=idx==4),
        ['Describe the whole scene.','Animate from the opening frame.','Connect both frames in order.',
         'Describe how the shot reaches the closing frame.',
         'Use up to 12 files total. Fill each row from 1 without gaps. Refer to <Picture 1>, <Video 1> or <Audio 1> in your prompt.'][idx]]


def settings():
    preview.settings(shared,gr,('h3neo_models','MiniMax H3'))
    shared.opts.add_option('h3_ffmpeg_path',shared.OptionInfo('','H3 FFmpeg executable (optional, blank for automatic detection)',section=('h3neo_models','MiniMax H3')))


def recommendations(show):
    description,choices=preferences.advice(show)
    return description,gr.update(choices=choices,value=None)


def opener(index):
    def open_folder(selected=None):
        return preferences.browse(index,selected)
    return open_folder


def path_hint(index,tip):
    def update_folder(selected):
        return gr.update(info=tip+' • '+sources.location(index,selected))
    return update_folder


def browser(kind):
    with gr.Accordion('Browse '+kind+' thumbnails',open=False):
        with gr.Row():
            query=gr.Textbox(label='Search names or folders',scale=3,elem_classes=['h3-tip-query'])
            all_names=gr.Checkbox(label='Include unrelated models',value=False,elem_classes=['h3-tip-all_names'])
        with gr.Row():
            back=gr.Button('Previous',size='sm',elem_classes=['h3-tip-back', 'h3-compact'])
            search=gr.Button('Search',size='sm',elem_classes=['h3-tip-search', 'h3-compact'])
            forward=gr.Button('Next',size='sm',elem_classes=['h3-tip-forward', 'h3-compact'])
        page=gr.State(1)
        grid=gr.HTML('Select Search to load local previews.')
        for button,delta in [(search,0),(back,-1),(forward,1)]:
            def callback(step):
                def load(q,show,n):
                    return visual.cards(kind,q,show,n+step if step else 1)
                return load
            button.click(callback(delta),[query,all_names,page],[grid,page],queue=False)


def choose_checkpoint(name,target,show,*models):
    i=int(target=='REF2VA')
    if not name:
        return [gr.update(),gr.update(),'']
    result=[gr.update(),gr.update()]
    try:
        valid=runtime.inventory()[0][i]
        if name not in valid:
            raise ValueError('Refresh model lists before selecting this checkpoint.')
        options=runtime.inventory(saved=models,show_all=show)[0][i]
        result[i]=gr.update(choices=sorted(set(options+[name])),value=name,info=TIPS[i]+" • "+sources.location(i,name))
        return result+[target+' selected • '+name+' • Click Remember models to keep this choice.']
    except Exception as exc:
        return result+[str(exc)]


def prompt_preview(mode,prompt,seconds,auto,style,*parts):
    if style==editor.SPLIT:
        try:
            prompt=editor.compose(mode,parts)
        except ValueError as exc:
            return str(exc)
        auto=True
    return core.format_prompt(mode,prompt,core.frames(seconds),auto) if prompt.strip() else ''


def switch_editor(style,mode,text,*parts):
    separate=style==editor.SPLIT
    values=editor.parse(text) if separate else parts
    if separate and mode!='REF2VA' and not any(values[:3]):
        values[:3]=parts[:3]
    return [gr.update(visible=not separate,value=text if separate else editor.raw_copy(mode,parts)),
            gr.update(visible=separate),gr.update(visible=mode=='REF2VA'),*values]


def apply_draft(draft):
    if not draft.strip():
        return [gr.update() for _ in range(7)]
    return [draft,*editor.parse(draft)]


def view_video(kind,video,legacy):
    sheet,text,raw,state=info_panel.present(kind,video,legacy)
    return sheet,text,raw,state,gr.update(interactive=bool(state)),gr.update(interactive=bool(text)),gr.update(interactive='seed' in state),gr.update(interactive=bool(raw))


def send_video(state):
    if not state:
        raise gr.Error("Load an H3 clip with a prompt first.")
    keys=('studio_mode','seed','steps','sampler','video_shift','audio_shift','short_edge',
          'target_seconds','aspect','include_audio','auto_format','h264_crf','smooth','sharpen')
    updates=[state[k] if k in state else gr.update() for k in keys]
    return [editor.RAW,gr.update(visible=False),gr.update(visible=True,value=state['prompt']),
            *editor.parse(state['prompt']),*updates]


def tab():
    try:
        catalog=core.choices(runtime.inventory(saved=defaults())[0],defaults())
    except Exception:
        traceback.print_exc()
        catalog=core.choices([[] for _ in range(9)],defaults())
    try:
        quality=read_settings()[1] or (False,False)
    except (OSError,ValueError):
        quality=(False,False)
    with gr.Blocks(analytics_enabled=False) as ui:
        if ERROR:
            gr.Textbox(value=ERROR,interactive=False,label='Backend diagnostics')
        with gr.Row():
            with gr.Column(scale=6):
                with gr.Row():
                    with gr.Column(scale=6):
                        summary=gr.HTML(value=selected_models('T2VA',*(catalog[i][1] for i in (0,1,7,8)),quality[0]))
                    gr.Button('⚙ H3 settings',scale=0,min_width=110,size='sm',elem_id='h3neo_open_settings',elem_classes=['h3-compact','h3-tip-open_settings'])
                mode=gr.Radio(core.MODES,value='T2VA',label='MiniMax H3',elem_classes=['h3-tip-mode'])
                hint=gr.Markdown('Describe the whole scene.')
                with gr.Row():
                    inputs=[gr.Image(label=label,type='pil',sources=['upload','clipboard'],
                                     height=240,visible=False) for label in core.SLOTS[:2]]
                with gr.Column(visible=False,elem_id='h3neo_refs') as refs:
                    gr.Markdown('**Pictures** · 9 slots')
                    with gr.Row(elem_id='h3neo_pics'):
                        inputs.extend(gr.Image(type='pil',sources=['upload','clipboard'],label=f'Picture {i}',height=150,min_width=100,interactive=True) for i in range(1,10))
                    gr.Markdown('**Videos**')
                    with gr.Row():
                        inputs.extend(gr.Video(label=f'Video {i}',sources=['upload'],height=180,min_width=160,interactive=True) for i in range(1,4))
                    gr.Markdown('**Audio**')
                    with gr.Row():
                        inputs.extend(gr.Audio(label=f'Audio {i}',sources=['upload'],type='filepath',min_width=180,interactive=True) for i in range(1,4))
                    with gr.Accordion('🎙 Breeze TTS 2 · voice cloning',open=False):
                        with gr.Row():
                            voice_sample=gr.Audio(elem_classes=['h3-tip-voicesample'],label='Voice sample · one speaker',sources=['upload'],type='filepath',interactive=True)
                            transcript=gr.Textbox(label='Exact words in the sample · required',elem_id='h3neo_transcript',elem_classes=['h3-tip-transcript'],lines=4,info='For best accuracy, include every word. If you hear a laugh, sigh or other sound, add the matching cue from Sound examples where it occurs.',placeholder='Transcribe the recording word for word.')
                        speech=gr.Textbox(label='New dialogue · English or Chinese',lines=3,elem_id='h3neo_speech',elem_classes=['h3-tip-speech'],placeholder='Type what you want the cloned voice to say. Use Sound examples to add sounds between words.')
                        gr.HTML(value=breeze.cue_buttons(),elem_id='h3neo_cues')
                        with gr.Accordion('Voice direction · optional',open=False):
                            delivery=gr.Textbox(elem_classes=['h3-tip-delivery'],label='How to say the whole line',placeholder='Whisper the entire sentence slowly, as if someone is asleep nearby.')
                            gr.Markdown('Leave blank to follow the sample. Use an inline cue like `(sigh)` for one sound.')
                        speak=gr.Button('🎙 Generate voice',size='sm',elem_classes=['h3-compact','h3-tip-speak'])
                        voice_clip=gr.State(None)
                        listen=gr.Audio(elem_classes=['h3-tip-listen'],label='Voice preview',interactive=False,format='wav')
                        with gr.Row(elem_id='h3neo_voice_actions'):
                            voice_save=gr.HTML(elem_classes=['h3-tip-voicesave'],value=breeze.NO_SAVE,elem_id='h3neo_voice_save')
                            destinations=[]
                            for number in (1,2,3):
                                assign=gr.Button(f'↗ Send to Audio {number}',size='sm',elem_classes=['h3-compact','h3-tip-voicesend'])
                                destinations.append(assign)
                        voice_status=gr.Textbox(elem_classes=['h3-tip-voicestatus'],label='Voice status',interactive=False,lines=2,value='2–15 seconds per clip · 15 seconds total. Set up the model in Settings → MiniMax H3 → Breeze TTS 2.')
                style=gr.Radio([editor.RAW,editor.SPLIT],value=editor.RAW,label='Prompt editor',elem_classes=['h3-tip-style'])
                prompt=gr.Textbox(label='Video prompt',lines=7,placeholder='Describe the shot, movement and sound.',elem_classes=['h3-tip-prompt'])
                with gr.Group(visible=False) as separate:
                    parts=[]
                    with gr.Group(visible=False) as ref_fields:
                        for i in range(3):
                            parts.append(gr.Textbox(label=editor.LABELS[i],placeholder=editor.HINTS[i],lines=2))
                    for i in range(3,6):
                        parts.append(gr.Textbox(label=editor.LABELS[i],placeholder=editor.HINTS[i],lines=6 if i==3 else 2))
                    gr.Markdown('H3 headings and frame alignment are automatic. Blank sound uses natural ambience. Blank music uses N/A.')
                with gr.Accordion('Vision Prompt Writer • optional',open=False):
                    direction=gr.Textbox(label='Direction',lines=3,placeholder='Describe the action, camera, exact dialogue and sounds. Explain how to use any video or audio references.',elem_classes=['h3-tip-direction'])
                    spoken_language=gr.Textbox(label='Spoken language • optional',placeholder='Translates quoted lines only. Explicit dialogue tags stay verbatim.',elem_classes=['h3-tip-spoken_language'])
                    gr.Markdown('The writer reads still images and your direction. On Windows x64, the first GGUF draft downloads the local llama.cpp runtime from GitHub if needed. Follow progress in the render panel.')
                    write_btn=gr.Button('✦ Write draft',elem_id='h3neo_write',elem_classes=['h3-tip-write_btn', 'h3-compact'])
                    writer_status=gr.Textbox(show_label=False,interactive=False,elem_id='h3neo_writer_status')
                    draft=gr.Textbox(label='AI draft • review and edit before applying',lines=4,elem_id='h3neo_draft',interactive=True,elem_classes=['h3-tip-draft'])
                    apply_btn=gr.Button('Use draft as video prompt',elem_classes=['h3-tip-apply_btn', 'h3-compact'])
                with gr.Accordion('Extra LoRAs • per video',open=False):
                    gr.Markdown('Choose compatible H3 LoRAs. Turbo stays in H3 settings. Click a thumbnail to add it, then edit its strength or delete its line.')
                    adapters=gr.Textbox(label='Selected LoRAs',lines=2,elem_id='h3neo_adapters',placeholder='<lora:name:0.8>',interactive=True,elem_classes=['h3-tip-adapters'])
                    with gr.Row():
                        gr.Button('Copy LoRAs from txt2img',elem_id='h3neo_from_txt2img',size='sm',elem_classes=['h3-compact','h3-tip-from_txt2img'])
                        gr.Button('Copy LoRAs from img2img',elem_id='h3neo_from_img2img',size='sm',elem_classes=['h3-compact','h3-tip-from_img2img'])
                    gr.HTML('<div id="h3neo_notice" role="status"></div>')
                    browser('LoRA')
                with gr.Row():
                    aspect=gr.Dropdown(['Auto','16:9','9:16','4:3','3:4','1:1','21:9'],value='Auto',label='Aspect',elem_classes=['h3-tip-aspect'])
                    short=gr.Dropdown(['384','512','640','768'],value='768',label='Short edge • px',elem_classes=['h3-tip-short'])
                    seconds=gr.Slider(1,15,value=10,step=.1,label='Target seconds',elem_classes=['h3-tip-seconds'])
                timing=gr.Markdown(core.timing(10))
                with gr.Column(elem_id='h3neo_setup'):
                    gr.Button('← Back to MiniMax H3',elem_id='h3neo_back',size='sm',elem_classes=['h3-compact','h3-tip-back'])
                    gr.Markdown('## MiniMax H3')
                    report,options=preferences.advice()
                    hardware=gr.Textbox(value=report,label='Local hardware and suggested starting point',interactive=False,lines=4)
                    with gr.Row():
                        unlock=gr.Checkbox(label='Show all downloads • include experimental and larger models',value=False,elem_classes=['h3-tip-unlock'])
                        scan=gr.Button('↻ Rescan hardware',size='sm',elem_classes=['h3-tip-scan', 'h3-compact'])
                    folder_status=gr.Textbox(label='Folder shortcut',interactive=False,lines=1)
                    with gr.Accordion('🎙 Breeze TTS 2 · voice model and download',open=False):
                        with gr.Row(elem_classes=['h3-model-row']):
                            voice_model=gr.Dropdown([breeze.AUTO,*breeze.BUILDS],value=breeze.preferred(),elem_classes=['h3-tip-voicemodel'],label='REF2VA voice model · saved automatically',interactive=True)
                            verify=gr.Button('↓ Get voice model',size='sm',scale=0,min_width=140,elem_classes=['h3-folder','h3-tip-breezecheck'])
                        voice_setup=gr.Textbox(label='Breeze model status',interactive=False,lines=2,value='Auto reuses installed files. Click Get voice model to check or download missing files. Auto downloads BF16 (about 7.7 GB) if needed.')
                        voice_model.input(breeze.remember_voice,[voice_model],[voice_setup],queue=False)
                        verify.click(breeze.download,[voice_model],[voice_setup])
                    with gr.Accordion('Vision writer • instructions and new models',open=False):
                        gr.Markdown('Edit the system prompt for each mode. Save before switching modes. Dialogue rules are added afterwards. Restore loads a draft. Save it to confirm.')
                        context_mode=gr.Radio(core.MODES,value='T2VA',label='Edit instructions for',elem_classes=['h3-tip-context_mode'])
                        context=gr.Textbox(label='Writer system prompt',value=preferences.read('T2VA'),lines=10,interactive=True,elem_classes=['h3-tip-context'])
                        with gr.Row():
                            store_context=gr.Button('Save instructions',elem_classes=['h3-tip-store_context', 'h3-compact'])
                            reset_context=gr.Button('Restore default draft',elem_classes=['h3-tip-reset_context', 'h3-compact'])
                            import_context=gr.Button('Load assistant.yaml draft',size='sm')
                            folder_context=gr.Button('Open instructions folder',elem_classes=['h3-tip-folder_context', 'h3-compact'])
                        context_status=gr.Textbox(label='Instructions status',interactive=False)
                        gr.Markdown('Check Hugging Face for recent official and community vision models. This sends public search terms only. Results may include future Qwen generations. No automatic downloads or upgrades.')
                        discover=gr.Button('Check for new Qwen models',elem_classes=['h3-tip-discover', 'h3-compact'])
                        results=gr.Textbox(label='Hugging Face results • unverified',interactive=False,lines=4)
                    gr.Markdown('### H3 models\nChanges apply immediately to this session. Click **Remember models** to save your selections outside the extension in the Forge folder under `minimax-h3/`. Forge’s Apply settings saves the FFmpeg path separately.')
                    gr.Markdown('**Frame modes** use FL2VA for text, first, last or both frames. **REF2VA** needs its own checkpoint and matching Turbo. Both families share the encoder and VAEs. Only set up the modes you use.')
                    checkpoint_target=gr.Radio(['FL2VA','REF2VA'],value='FL2VA',label='Apply checkpoint thumbnail to',elem_classes=['h3-tip-checkpoint_target'])
                    checkpoint_pick=gr.Textbox(elem_id='h3neo_pick',interactive=True,show_label=False)
                    browser('Checkpoint')
                    gr.Markdown('Uses Forge model folders. Select INT4 ConvRot, INT8 ConvRot or BF16 for the H3 encoder. NVFP4 AWQ is disabled.')
                    with gr.Accordion('Download models',open=False):
                        gr.Markdown('Downloads directly from Hugging Face. Weights can exceed 20 GB per file. Existing files are left untouched.')
                        pick=gr.Dropdown(options,value=None,label='Model to download',filterable=True,elem_classes=['h3-tip-pick'])
                        target=gr.Textbox(label='Source and destination',value=downloads.describe(None),interactive=False,lines=2)
                        with gr.Row():
                            fetch=gr.Button('Download',size='sm',elem_id='h3neo_fetch',elem_classes=['h3-tip-fetch', 'h3-compact'])
                            cancel=gr.Button('Stop',size='sm',elem_classes=['h3-tip-cancel', 'h3-compact'])
                            poll=gr.Button('Check download',size='sm',elem_id='h3neo_fetch_poll',elem_classes=['h3-tip-poll', 'h3-compact'])
                        transfer_status=gr.Textbox(label='Download status',value=downloads.status(),interactive=False,lines=2,elem_id='h3neo_transfer')
                    with gr.Row():
                        show_all=gr.Checkbox(label='Show all Forge models • include unrelated names',value=False,elem_classes=['h3-tip-show_all'])
                        refresh_btn=gr.Button('↻ Refresh model lists',size='sm',elem_classes=['h3-tip-refresh_btn', 'h3-compact'])
                    gr.Markdown('Folder opens the selected model’s location. H3 names work in filenames or folders, including MM H3 and MiniMax H3.')
                    models=[]
                    rows=[]
                    for i,(label,(choices,value)) in enumerate(zip(core.LABELS,catalog)):
                        with gr.Row(elem_classes=['h3-model-row']) as row:
                            rows.append(row)
                            models.append(gr.Dropdown(choices,value=value,label=label,info=TIPS[i]+' • '+sources.location(i,value),
                                                      interactive=True,elem_id=f"h3neo_model_{i}",filterable=True,scale=1,min_width=200,elem_classes=['h3-model-choice',f'h3-tip-model{i}']))
                            models[i].do_not_save_to_config=True
                            models[i].input(path_hint(i,TIPS[i]),[models[i]],[models[i]],queue=False,show_progress='hidden')
                            gr.Button('📂 Folder',size='sm',min_width=0,scale=0,elem_classes=['h3-folder','h3-tip-folder']).click(opener(i),[models[i]],[folder_status],queue=False)
                    enhance=gr.Checkbox(label='Enhanced Latent Upscale • tiled refinement',value=quality[0],elem_classes=['h3-tip-enhance'],
                                        info='Optional detail pass after H3 latent 2×. Takes extra time. Click Remember models to keep this choice.')
                    enhance.do_not_save_to_config=True
                    low=gr.Checkbox(label='Lower VRAM for latent 2× • overlapping time windows',value=quality[1],elem_classes=['h3-tip-low'])
                    low.do_not_save_to_config=True
                    gr.Markdown('Both options require the H3 latent upscaler. A 512 px short edge becomes 1024 px. Leave **Forge frame upscaler** at **None** when using latent 2×.')
                    gr.Markdown('The optional writer is separate from the H3 encoder. For GGUF, put the weights and matching mmproj together in a writer subfolder and refresh. Windows x64 setup runs automatically on the first draft. The included download for the REF2VA Turbo LoRA uses 4 steps.')
                    profiles.panel(gr,models[7],catalog[7][1])
                    check_mode=gr.Radio(['FL2VA','REF2VA'],value='FL2VA',label='Check files for',elem_classes=['h3-tip-check_mode'])
                    with gr.Row():
                        check_btn=gr.Button('✓ Check model files',size='sm',elem_classes=['h3-tip-check_btn', 'h3-compact'])
                        restore_btn=gr.Button('↶ Restore saved models',elem_id='h3neo_restore',size='sm',elem_classes=['h3-tip-restore','h3-compact'])
                        save_btn=gr.Button('Remember models',size='sm',elem_classes=['h3-tip-save_btn', 'h3-compact'])
                    connection=gr.Textbox(label='Model status',interactive=False,lines=5)
                with gr.Accordion('Sampling and output',open=False):
                    gr.Markdown('**ⓘ Starting points** · Res Multistep · Simple (fixed) · CFG 1 · 24 FPS. Match steps to the selected LoRA.\n\n**FL2VA Turbo** 8 steps · **REF2VA Turbo** 4 steps · **Without Turbo** try 20 steps.')
                    with gr.Row():
                        sampler=gr.Dropdown(['Res Multistep','Euler'],value='Res Multistep',label='Sampler · Simple scheduler',elem_classes=['h3-tip-sampler'])
                        steps=gr.Slider(1,60,value=8,step=1,label='Steps',elem_classes=['h3-tip-steps'])
                        strength=gr.Slider(0,2,value=1,step=.05,label='Turbo strength',elem_classes=['h3-tip-strength'])
                    with gr.Row():
                        vs=gr.Slider(.1,30,value=12,step=.1,label='Video shift',elem_classes=['h3-tip-vs'])
                        aus=gr.Slider(.1,15,value=3,step=.1,label='Audio shift',elem_classes=['h3-tip-aus'])
                    with gr.Row():
                        up=gr.Dropdown(upscale.upscaler_names(),value=upscale.OFF,label='Forge frame upscaler',elem_classes=['h3-tip-up'])
                        scale=gr.Slider(1,4,value=2,step=.25,label='Upscale by',elem_classes=['h3-tip-scale'])
                    reserve=gr.Checkbox(label='Memory saver · reduce peak VRAM',value=True,elem_classes=['h3-tip-reserve'])
                    sparse=gr.Checkbox(label='Sparse attention · experimental speed option',value=False,elem_classes=['h3-tip-sparse'])
                    gr.Markdown('**⚡ Quick test** · 384–512 px, 5 seconds, no upscale. Leave Memory saver on if VRAM is tight.\n\n**✦ Detail** · Compare 640–768 px at the same seed. Try latent 2× separately. Sparse attention can change fine detail.')
            with gr.Column(scale=5):
                go=gr.Button('Generate video',variant='primary',elem_id='h3neo_generate',interactive=not ERROR)
                stop=gr.Button('Interrupt',variant='stop',elem_id='h3neo_interrupt',visible=False,interactive=True)
                ticket=gr.State(value=None)
                live=gr.HTML(value=meter.display(),elem_id='h3neo_live')
                enabled=gr.Checkbox(label='▶ Live motion preview',value=False,elem_classes=['h3-tip-motion'],
                                    info='Updates after sampling passes. Configure under Settings → MiniMax H3 before starting.')
                seen=gr.State(value=None)
                motion=gr.HTML(value='',elem_id='h3neo_motion')
                video=gr.Video(label='Result',interactive=False,elem_id='h3neo_result')
                inspect_btn=gr.Button('↻ Refresh progress',size='sm',elem_id='h3neo_poll',elem_classes=['h3-tip-inspect_btn', 'h3-compact'])
                status=gr.Textbox(label='Render status',lines=3,interactive=False,
                                  value='Choose H3 models before your first render. Forge image settings stay separate.')
                with gr.Row():
                    seed=gr.Textbox(label='Seed • -1 for random',value='-1',elem_classes=['h3-tip-seed'])
                    audio=gr.Checkbox(label='Include generated audio',value=True,elem_classes=['h3-tip-audio'])
                with gr.Accordion('Video export',open=False):
                    crf=gr.Slider(1,30,value=10,step=1,label='H.264 quality · CRF',elem_classes=['h3-tip-crf'],
                                  info='Lower keeps more detail. Try 10 for quality or 16–18 for smaller files. Applies to every MP4.')
                    embed=gr.Checkbox(label='Embed prompt and settings in MP4',value=True,elem_classes=['h3-tip-embed'],
                                      info='Anyone with the file can read these details. Turn off before rendering a private prompt.')
                    gr.Markdown('**Final video**')
                    smooth=gr.Checkbox(label='Smoother motion · 48 FPS',info='Adds estimated frames between the originals. Slow on CPU and may cause ghosting around fast movement.',value=False,elem_classes=['h3-tip-smooth'])
                    sharpen=gr.Checkbox(label='Mild edge sharpening',info='Makes outlines look crisper by increasing contrast along edges. Leave off if you see grain or bright halos.',value=False,elem_classes=['h3-tip-sharpen'])
                    gr.Markdown('One MP4 per render. Choose 48 FPS for interpolated motion or leave it off for native 24 FPS.')
                privacy=gr.Markdown(export_notice(True))
                embed.change(export_notice,[embed],[privacy],queue=False,show_progress='hidden')
                with gr.Accordion('Prompt details • optional',open=False):
                    formatted=gr.Textbox(label='H3 prompt preview • read only',lines=3,interactive=False)
                    auto=gr.Checkbox(label='Automatically format all-in-one prompts',value=True,elem_classes=['h3-tip-auto'])
        summary_inputs=[mode,models[0],models[1],models[7],models[8],enhance]
        for field in summary_inputs:
            field.change(selected_models,summary_inputs,[summary],queue=False,show_progress='hidden')
        mode.change(change_mode,[mode],inputs[:2]+[refs,hint],queue=False)
        checkpoint_pick.change(choose_checkpoint,[checkpoint_pick,checkpoint_target,show_all]+models,models[:2]+[connection],queue=False)
        mode.change(lambda m: gr.update(visible=m=='REF2VA'),[mode],[ref_fields],queue=False)
        style.input(switch_editor,[style,mode,prompt]+parts,[prompt,separate,ref_fields]+parts,queue=False)
        seconds.change(core.timing,[seconds],[timing],queue=False)
        unlock.change(recommendations,[unlock],[hardware,pick],queue=False)
        scan.click(recommendations,[unlock],[hardware,pick],queue=False)
        context_mode.change(preferences.read,[context_mode],[context],queue=False)
        reset_context.click(preferences.vision_instructions,[context_mode],[context],queue=False)
        store_context.click(preferences.save,[context_mode,context],[context_status],queue=False)
        import_context.click(preferences.import_character,[context_mode],[context,context_status],queue=False)
        folder_context.click(opener(9),[],[folder_status],queue=False)
        discover.click(preferences.discover,[],[results])
        pick.change(downloads.describe,[pick],[target],queue=False)
        fetch.click(downloads.start,[pick],[transfer_status],queue=False)
        cancel.click(downloads.cancel,[],[transfer_status],queue=False)
        poll.click(downloads.status,[],[transfer_status],queue=False,show_progress="hidden")
        speak.click(breeze.preview_voice,[voice_sample,transcript,speech,delivery,voice_model],[listen,voice_clip,voice_status,voice_save])
        for number,button in enumerate(destinations,1):
            button.click(breeze.target_slot(number),[voice_clip]+inputs[2:],inputs[-3:]+[voice_status])
        restore_btn.click(breeze.preferred,[],[voice_model],queue=False,show_progress="hidden")
        refresh_btn.click(refresh,[show_all]+models,models+[connection])
        show_all.change(refresh,[show_all]+models,models+[connection])
        restore_btn.click(restore,[show_all],models+[enhance,low,connection],queue=False,show_progress="hidden")
        save_btn.click(save,models+[enhance,low],[connection],queue=False)
        check_btn.click(check,[check_mode]+models,[connection])
        write_btn.click(write,[mode,seconds,direction,models[7],spoken_language]+inputs,[draft,writer_status])
        apply_btn.click(apply_draft,[draft],[prompt]+parts,queue=False)
        for source in [mode,prompt,seconds,auto,style]+parts:
            source.change(prompt_preview,[mode,prompt,seconds,auto,style]+parts,[formatted],queue=False,show_progress='hidden')
        inspect_btn.click(preview.poll,[ticket,seen],[live,motion,seen],queue=False,show_progress="hidden")
        stop.click(stop_video,[ticket],[stop],queue=False,show_progress='hidden')
        started=go.click(begin_video,[],[ticket,go,stop],queue=False,show_progress='hidden')
        rendered=started.then(generate,[mode,prompt,aspect,short,seconds,seed,steps,vs,aus,strength,sampler,audio,auto,up,scale,sparse]+inputs+models+[low,crf,reserve,smooth,sharpen,enhance,adapters,style]+parts+[embed,enabled,ticket],[video,status])
        rendered.then(lambda: ("",None),[],[motion,seen],queue=False,show_progress="hidden")
        rendered.then(end_video,[ticket],[ticket,go,stop],queue=False,show_progress='hidden')
    with gr.Blocks(analytics_enabled=False) as details:
        with gr.Row(elem_id="h3neo_info"):
            with gr.Column(scale=1,min_width=310):
                source_kind=gr.Radio(["Video","Legacy JSON"],value="Video",show_label=False,container=False)
                clip=gr.Video(label="Source",sources=["upload"],format=None,interactive=True,elem_id="h3neo_source")
                old=gr.File(label="Older H3 settings",file_types=[".json"],type="filepath",visible=False)
                gr.Markdown("Drop the original MP4 here to play it and inspect its settings. For older renders, choose **Legacy JSON**.")
            with gr.Column(scale=1,min_width=310):
                state=gr.State(None)
                report=gr.HTML(info_panel.panel("Drop a video to see the prompt and generation settings.","",{}),elem_id="h3neo_sheet")
                with gr.Row(elem_id="h3neo_actions"):
                    send=gr.Button("Send to MiniMax H3",interactive=False,min_width=146,elem_id="h3neo_send")
                    copy_prompt=gr.Button("Copy prompt",interactive=False,min_width=105,elem_id="h3neo_copy_prompt")
                    copy_seed=gr.Button("Copy seed",interactive=False,min_width=95,elem_id="h3neo_copy_seed")
                    copy_settings=gr.Button("Copy settings",interactive=False,min_width=110,elem_id="h3neo_copy_settings")
                gr.Markdown("**Send** replaces the prompt and supported video settings. Check your models, LoRAs and reference media before generating.")
                with gr.Accordion("Original prompt and raw metadata", open=False):
                    scene=gr.Textbox(label="Prompt or video comment",lines=4,interactive=False,show_copy_button=True,elem_id="h3neo_original")
                    values=gr.Textbox(label="Settings and tags",lines=7,interactive=False,show_copy_button=True,elem_id="h3neo_tags")
        source_kind.change(lambda k:(gr.update(visible=k=="Video"),gr.update(visible=k=="Legacy JSON")),
                           [source_kind],[clip,old],queue=False)
        for source in (source_kind,clip,old):
            source.change(view_video,[source_kind,clip,old],[report,scene,values,state,send,copy_prompt,copy_seed,copy_settings],
                          queue=False,show_progress="hidden")
        sent=send.click(send_video,[state],[style,separate,prompt]+parts+[mode,seed,steps,sampler,vs,aus,short,
                        seconds,aspect,audio,auto,crf,smooth,sharpen],queue=False,show_progress="hidden")
        sent.then(lambda:None,[],[],js="() => { window.h3neoShowVideoTab?.(); return []; }",queue=False,show_progress="hidden")
    return [(ui,'MiniMax H3','h3neo'),(details,'Video Info','h3neo_video_info')]


script_callbacks.on_ui_settings(settings)
script_callbacks.on_ui_tabs(tab)
