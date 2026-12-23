(() => {
    if (window.h3neoVoice) return;
    window.h3neoVoice = true;
    const app = () => typeof gradioApp === "function" ? gradioApp() : document;
    document.addEventListener("focusin", event => {
        const field = event.target;
        if (!field.matches?.("#h3neo_transcript textarea, #h3neo_speech textarea")) return;
        const label = app().querySelector("#h3neo_cue_target");
        if (!label) return;
        const sample = field.matches("#h3neo_transcript textarea");
        label.dataset.target = sample ? "transcript" : "speech";
        label.textContent = sample ? "Exact words in the sample" : "New dialogue";
    });
    document.addEventListener("click", async event => {
        const cue = event.target.closest?.("#h3neo_cues button[data-h3cue]");
        if (cue) {
            const root = app();
            const sample = root.querySelector("#h3neo_cue_target")?.dataset.target === "transcript";
            const field = root.querySelector(sample ? "#h3neo_transcript textarea" : "#h3neo_speech textarea");
            if (!field) return;
            const before = field.value.slice(0, field.selectionStart);
            const after = field.value.slice(field.selectionEnd);
            const pad = before && !/\s$/.test(before) ? " " : "";
            const tail = /^[\s,.!?，。！？]/.test(after) ? "" : " ";
            field.focus({preventScroll:true});
            field.setRangeText(pad + cue.dataset.h3cue + tail,field.selectionStart,field.selectionEnd,"end");
            field.dispatchEvent(new Event("input", {bubbles:true}));
            return;
        }
        const link = event.target.closest?.("#h3neo_voice_save a[download]");
        if (!link || !window.showSaveFilePicker || !window.isSecureContext || link.dataset.fallback) return;
        event.preventDefault();
        let stream;
        try {
            const file = await window.showSaveFilePicker({
                suggestedName:link.download, types:[{description:"WAV audio",accept:{"audio/wav":[".wav"]}}]
            });
            const bytes = Uint8Array.from(atob(link.href.split(",")[1]), c=>c.charCodeAt(0));
            stream = await file.createWritable();
            await stream.write(bytes);
            await stream.close();
        } catch (err) {
            if (stream) await stream.abort().catch(()=>{});
            if (err.name === "AbortError") return;
            link.dataset.fallback = "1";
            link.click();
            delete link.dataset.fallback;
        }
    });
})();
