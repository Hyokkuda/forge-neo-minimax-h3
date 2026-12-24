(() => {
    if (window.h3neoHelp) return;
    window.h3neoHelp = true;
    const tips = {
        voicesample:"Upload a clear recording of one speaker you have permission to use. Avoid background music and overlapping voices.",
        transcript:"Required for voice cloning. For best accuracy, match the recording word for word, including repetitions. Use Sound examples to mark sounds you actually hear.",
        speech:"Write the new line in English or Chinese. Place the cursor where you want a sound, then pick a cue from Sound examples.",
        delivery:"Optional. Describe how to say the entire line, such as slowly or in a whisper. Leave blank to follow the sample.",
        listen:"Listen to the latest take. After changing the script or sample, generate again before saving or sending.",
        voicesave:"Generate a voice first, then save the latest take as a WAV. Your browser may use its Downloads folder.",
        voicestatus:"Check generation results and the time available for REF2VA audio. The three slots share a 15-second limit.",
        voicemodel:"Auto looks for an installed model first. Your choice is saved automatically. Use Get voice model to check for missing files.",
        speak:"Generate the new line using the uploaded voice. Forge frees GPU memory first. Breeze exits before you render.",
        breezecheck:"Find an installed copy or download the selected model and audio tokenizer from Hugging Face. Auto downloads BF16 if needed (about 7.7 GB).",
        voicesend:"Copy the last generated recording to this numbered audio slot. Existing audio stays in place. Generate again after editing the text.",
        motion:"Show a silent loop of the current prediction. Early passes are rough. This updates between passes, then holds during refinement and disappears after generation.",
        sampler:"The sampler decides how noise is removed. Start with Res Multistep. Try Euler with the same seed and steps to compare motion and texture. The Simple scheduler fixes how noise levels are spaced across steps.",
        steps:"Each step is another pass over your video. Start at 8 for the bundled frame Turbo, 4 for reference Turbo, or 20 without Turbo. More steps cost time and can make a Turbo result worse.",
        strength:"Controls only the speed LoRA selected in Settings. Start at 1. To test without Turbo, choose (off) in Settings and try 20 steps.",
        vs:"Changes how the video model spends its denoising steps across noise levels. Start at 12. Compare small changes with a fixed seed. This does not set playback speed.",
        aus:"Changes the noise schedule for sound. Start at 3. This does not adjust volume or move the soundtrack in time.",
        embed:"Saves the prompt, model names, seed and settings in each MP4. Switch off for private prompts. No separate JSON file is created.",
        crf:"Controls compression when saving. Start at 10 for detail or compare 16–18 for smaller files. Lower values preserve more of the rendered image but cannot recover missing detail.",
        up:"Enlarges decoded frames using a Forge image upscaler. Set to None for faster previews or when using the H3 latent upscaler.",
        scale:"Applies only to the Forge frame upscaler. 2× doubles width and height, producing four times as many pixels per frame.",
        reserve:"Splits large calculations into smaller pieces and asks Forge for 3 GiB of extra sampling space. Leave on for tight VRAM. More model transfers can slow generation.",
        sparse:"From 20% through the end of sampling, eligible layers can skip some attention work (tau 1.3). May speed up longer clips. Turn off to compare detail and motion consistency.",
        enhance:"Adds a low-strength diffusion pass to each enlarged region before decoding. Can improve texture but adds time and may alter details. Requires the H3 2× model.",
        low:"Processes the 2× latent upscale in overlapping groups of frames. Try this when enlargement runs out of GPU memory. It can take longer.",
        smooth:"FFmpeg estimates intermediate frames on the CPU. This can smooth pans but may create double edges on hands or fast action. Saves one 48 FPS MP4. Leave off for 24 FPS.",
        sharpen:"FFmpeg gently increases brightness contrast along outlines in the final video. Useful for slightly soft line art. It cannot restore lost texture or increase resolution.",
        audio:"Include the generated soundtrack in the video. Keep the audio VAE selected even when exporting without sound.",
        seed:"Use -1 for a new random starting point. Reuse a result’s seed when comparing settings. Change one option at a time.",
        short:"Sets the smaller side before upscaling. Try 384 or 512 for quick drafts. Higher values can improve detail but require more time and memory.",
        seconds:"Sets the approximate duration. H3 uses specific frame counts at 24 FPS. Check the actual duration below the slider. Try 5 seconds first.",
        aspect:"Auto follows the first picture within the supported aspect range. Without a picture it starts at 4:3. Dimensions round to multiples of 32.",
        mode:"T2VA uses text. I2VA starts from an image. FL2VA connects two frames. L2VA ends on an image. REF2VA uses numbered reference media.",
        style:"All in one accepts a full prompt. Separate fields builds the H3 headings for you. Review custom formatting after switching.",
        auto:"Adds missing H3 structure and frame timing in All in one. Disable for manually formatted text. Separate fields always builds its own structure.",
        prompt:"Describe visible action in order, camera movement, exact spoken words and sound. Set the duration separately.",
        direction:"Tell the writer what should happen. Use <d>[English] Your line.</d> to preserve pronunciation spellings exactly. The writer sees still images only, so describe any video and audio references.",
        spoken_language:"Leave blank to preserve the language of each quoted line. Translates plain quotes only. Explicit dialogue tags keep their words and language.",
        draft:"Edit the AI suggestion here. It only replaces your prompt when you choose Use draft.",
        write_btn:"Run the local vision model to draft a prompt. This may unload other GPU models. It does not render a video.",
        apply_btn:"Replace your current video prompt and separate fields with the draft. Copy any text you want to keep first.",
        adapters:"One compatible <lora:name:weight> per line. Edit a weight or delete a line to remove it. Keep Turbo separate.",
        from_txt2img:"Copy standard LoRA tags from the positive txt2img prompt. The source stays unchanged. Check H3 compatibility.",
        from_img2img:"Copy standard LoRA tags from the positive img2img prompt. The source stays unchanged. Check H3 compatibility.",
        query:"Search local model names and paths. Leave blank and press Search to browse all matching cards.",
        all_names:"Include non-H3 files in this thumbnail search. Their appearance does not confirm compatibility.",
        back:"Show the previous page of model previews.", forward:"Show the next page of model previews.",
        search:"Load up to 12 local previews per page using the current search and filters.",
        open_settings:"Select or download H3 models, edit writer instructions and check hardware recommendations.",
        return_tab:"Go back to video generation. Remember models first if you want selections to survive a restart.",
        inspect_btn:"Read the current processing stage and estimated time left for that stage. This does not restart the job.",
        generate:"Start a local H3 render. The button becomes Interrupt while the job runs.",
        interrupt:"Request a stop at the next safe point. A running GPU operation can take time to finish.",
        folder:"Open the selected model’s folder on the Forge computer. With no selection, use a matching folder or create the default if needed.",
        scan:"Read local GPU memory and system RAM again and refresh download suggestions. Existing model selections stay unchanged.",
        unlock:"Include experimental and larger downloads. These may exceed available VRAM or need a different Transformers version.",
        context_mode:"Choose which mode’s writer instructions to edit. Save your current changes before switching.",
        context:"Persistent instructions for the local prompt writer. These affect future drafts for this mode only.",
        store_context:"Save these instructions locally for the selected mode. The next draft uses them.",
        reset_context:"Load the built-in instructions into the editor. Save to replace your stored version.",
        folder_context:"Open the folder containing your saved per-mode writer instructions on the Forge computer.",
        discover:"Search public Hugging Face listings for newer Qwen vision models. This does not download weights or verify compatibility.",
        checkpoint_target:"Choose which checkpoint selector a thumbnail click will update. The image checkpoint at the top stays separate.",
        pick:"Choose one item to inspect its source and destination. Download starts only when you press Download.",
        fetch:"Download the selected weights to the Forge machine and verify file hashes. Large models may occupy tens of gigabytes.",
        cancel:"Stop the download after the current network operation. Pick the same model later to attempt a resume.",
        poll:"Refresh download and verification progress without starting a new transfer.",
        show_all:"Show installed files even when their names do not match H3 filters. This does not change the download list.",
        refresh_btn:"Rescan local model folders after copying or downloading files. Select your models and use Remember models.",
        check_mode:"Choose which checkpoint family to validate. This does not switch the current video mode.",
        check_btn:"Check the selected family, required files, headers and FFmpeg location. This does not run a test render.",
        restore:"Reapply the last saved H3 model choices. This replaces unsaved selections in this session.",
        save_btn:"Save model selections under minimax-h3 in your Forge folder so they survive extension updates. Sampling options and writer instructions are managed separately.",
        model0:"The frame checkpoint handles text, opening frames, closing frames and paired frames. Select the FL2VA family.",
        model1:"Reference generation needs a REF2VA checkpoint. A generic or hybrid filename may fail the family check.",
        model2:"Required H3 encoder. INT4 ConvRot saves memory. This is separate from the optional writer. NVFP4 AWQ is disabled.",
        model3:"Converts H3 video latents into visible frames. Use the H3 video VAE, typically FP16.",
        model4:"Decodes the generated soundtrack. Use the H3 audio VAE, typically FP32, even for silent exports.",
        model5:"Optional acceleration for the four frame modes. Use 8 steps with the bundled Turbo and start at strength 1.",
        model6:"Optional acceleration for REF2VA. Use 4 steps with the bundled reference Turbo and start at strength 1.",
        model7:"Optional local assistant for drafting prompts. Choose a Transformers vision folder or a linked GGUF with its mmproj. Choose off for manual prompts.",
        model8:"Upscale before video decoding. A 512 px short edge becomes 1024 px. Leave off for fast previews. Do not combine with a Forge frame upscaler."
    };
    const root=()=>typeof gradioApp==="function"?gradioApp():document;
    const keyOf=el=>{
        const id={h3neo_generate:"generate",h3neo_interrupt:"interrupt",h3neo_back:"return_tab"}[el.id];
        if(id) return id;
        const cls=Array.from(el.classList||[]).find(s=>s.startsWith("h3-tip-"));
        return cls?.slice(7);
    };
    let box, timer, owner, focus;
    function hide(){
        clearTimeout(timer);
        if(box) box.hidden=true;
        if(focus){
            const ids=(focus.getAttribute("aria-describedby")||"").split(/\s+/).filter(id=>id && id!=="h3neo_help_bubble");
            if(ids.length) focus.setAttribute("aria-describedby",ids.join(" "));
            else focus.removeAttribute("aria-describedby");
        }
        focus=owner=null;
    }
    function enter(e){
        const node=e.composedPath().find(n=>n.classList && tips[keyOf(n)]);
        if(!node){if(owner) hide();return;}
        if(owner===node && e.type==="pointerover") return;
        hide();
        if(e.pointerType==="touch") return;
        owner=node;
        const key=keyOf(node);
        const focused=e.type==="focusin";
        timer=setTimeout(()=>{
            if(!node.isConnected || !node.getClientRects().length) return hide();
            if(!box){
                box=document.createElement("div");
                box.id="h3neo_help_bubble";
                box.setAttribute("role","tooltip");
                document.body.appendChild(box);
            }
            const title=document.createElement("strong");
            title.textContent="ⓘ  MiniMax H3";
            box.replaceChildren(title,document.createTextNode(tips[key]));
            box.hidden=false;
            if(focused){
                focus=e.target;
                focus.setAttribute("aria-describedby",((focus.getAttribute("aria-describedby")||"")+" "+box.id).trim());
            }
            const r=node.getBoundingClientRect();
            const x=focused?r.left:e.clientX, y=focused?r.bottom:e.clientY;
            const h=box.offsetHeight;
            box.style.left=Math.max(10,Math.min(x+10,innerWidth-box.offsetWidth-12))+"px";
            box.style.top=Math.max(8,y+h+24>innerHeight?(focused?r.top:y)-h-14:y+16)+"px";
        },focused?150:520);
    }
    for(const name of ["pointerover","focusin"]) document.addEventListener(name,enter,true);
    for(const name of ["pointerout","focusout"]) document.addEventListener(name,e=>{
        if(owner && owner.contains(e.target) && !owner.contains(e.relatedTarget)) hide();
    },true);
    for(const name of ["scroll","pointerdown"]) document.addEventListener(name,()=>{if(owner) hide();},true);
    document.addEventListener("keydown",e=>{if(owner) hide();},true);
    window.addEventListener("blur",hide);
    // Read the closed selector's height, excluding its label and path.
    const seen=new WeakSet();
    const observer=new ResizeObserver(entries=>{
        for(const {target} of entries){
            const row=target.closest(".h3-model-row");
            const field=target.closest(".h3-model-choice");
            if(!row || !field) continue;
            const r=target.getBoundingClientRect();
            if(r.height<24 || r.height>80) continue;
            row.style.setProperty("--h3-field-height",r.height+"px");
            const gap=field.getBoundingClientRect().bottom-r.bottom;
            row.style.setProperty("--h3-field-bottom",Math.max(0,Math.min(12,gap))+"px");
        }
    });
    function attach(){
        for(const field of root().querySelectorAll(".h3-model-choice")){
            const input=field.querySelector("input");
            const wrap=input?.closest(".wrap")||input?.parentElement;
            if(wrap && !seen.has(wrap)){seen.add(wrap);observer.observe(wrap);}
        }
    }
    if(typeof onUiUpdate==="function") onUiUpdate(attach);
    else setInterval(attach,2000);
    attach();
})();
