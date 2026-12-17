(() => {
    if (window.h3neoControls) return;
    window.h3neoControls = true;
    const root = () => typeof gradioApp === "function" ? gradioApp() : document;
    const find = s => root().querySelector(s);
    const field = id => find("#"+id+" textarea, #"+id+" input");
    const send = (el,value) => {
        Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el),"value").set.call(el,value);
        el.dispatchEvent(new Event("input",{bubbles:true}));
    };
    const reveal = el => el?.scrollIntoView({block:"start",behavior:"smooth"});
    function tab(label,selector) {
        const button = Array.from(root().querySelectorAll(selector)).find(b=>b.textContent.trim()===label);
        button?.click();
        return Boolean(button);
    }
    function dock() {
        const panel=find("#h3neo_setup");
        const anchor=find("#setting_h3_ffmpeg_path");
        if (panel && !panel.dataset.inline && anchor && panel.parentNode!==anchor.parentNode)
            anchor.parentNode.insertBefore(panel,anchor);
        return panel;
    }
    // A Forge build without the Settings anchor keeps the live controls in H3.
    setInterval(dock,1500);
    const main = name => tab(name,"#tabs > .tab-nav button, #tabs > div:first-child button, #tabs > [role=tablist] button");
    document.addEventListener("click",e=>{
        const hit=s=>e.target.closest?.(s);
        if (hit("#h3neo_open_settings")) {
            dock();
            if (!main("Settings")) return reveal(find("#h3neo_setup"));
            setTimeout(()=>{
                tab("MiniMax H3","#tab_settings button, #settings button, #settings_tabbar button");
                setTimeout(()=>{
                    const panel=dock();
                    if (!panel?.getClientRects().length) {
                        main("MiniMax H3");
                        const btn=find("#h3neo_open_settings");
                        if(panel && btn) {
                            btn.after(panel);
                            panel.dataset.inline="1";
                        }
                    }
                    reveal(panel);
                },250);
            },150);
            return;
        }
        if (hit("#h3neo_back")) {
            main("MiniMax H3");
            return setTimeout(()=>reveal(find("#h3neo_open_settings")),100);
        }
        const card=hit("[data-h3-name]");
        if (card?.dataset.h3Kind==="Checkpoint") {
            const el=field("h3neo_pick");
            if(el) {send(el,"");setTimeout(()=>send(el,card.dataset.h3Name),60);}
            return;
        }
        const source=hit("#h3neo_from_txt2img")?"txt2img":hit("#h3neo_from_img2img")?"img2img":null;
        if (!source && !card) return;
        const box=field("h3neo_adapters");
        const notice=find("#h3neo_notice");
        if (!box || !notice) return;
        const tags=card?["<lora:"+card.dataset.h3Name+":1>"]:
            (field(source+"_prompt")?.value||"").match(/<lora:[^:<>]+:[-+0-9.eE]+>/gi)||[];
        const lines=box.value.split("\n").filter(x=>x.trim());
        const old=lines.length;
        for(const tag of tags) {
            const name=tag.split(":")[1];
            if(!lines.some(x=>x.split(":")[1]===name)) lines.push(tag);
        }
        if(lines.length>old) send(box,lines.join("\n"));
        notice.textContent=!tags.length?"Select LoRA cards in "+source+" first. Use standard <lora:name:weight> tags.":
            lines.length===old?"Already selected.":"Added "+(lines.length-old)+" LoRA(s). Check H3 compatibility before generating.";
    },true);
})();
