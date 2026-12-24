// Bind once, including after Forge rebuilds the UI.
(() => {
    if (window.h3neoShowVideoTab) return;
    const root = () => typeof gradioApp === 'function' ? gradioApp() : document;
    window.h3neoShowVideoTab = () => {
        const tabs = root().querySelectorAll('#tabs > .tab-nav button, #tabs > div:first-child button, #tabs > [role=tablist] button');
        Array.from(tabs).find(b => b.textContent.trim() === 'MiniMax H3')?.click();
    };
    const field = id => root().querySelector('#'+id+' textarea, #'+id+' input')?.value || '';
    async function copy(value) {
        if (!value) return false;
        try {
            await navigator.clipboard.writeText(value);
            return true;
        } catch {
            const el = document.createElement('textarea');
            el.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
            document.body.appendChild(el);
            el.value = value;
            el.select();
            try { return document.execCommand('copy'); }
            catch { return false; }
            finally { el.remove(); }
        }
    }
    document.addEventListener('click', async event => {
        const control = event.composedPath().find(e => e.id?.startsWith('h3neo_copy_') && e.closest('#h3neo_actions'));
        if (!control || control.disabled || control.dataset.busy) return;
        let value = field('h3neo_tags');
        if (control.id === 'h3neo_copy_prompt') value = field('h3neo_original');
        if (control.id === 'h3neo_copy_seed') {
            try { value = String(JSON.parse(value).seed ?? ''); } catch { value = ''; }
        }
        const button = control.querySelector('button') || control;
        const label = button.textContent;
        control.dataset.busy = 'true';
        button.textContent = (await copy(value)) ? '✓ Copied' : 'Use raw fields';
        setTimeout(() => { button.textContent = label; delete control.dataset.busy; }, 1450);
    });
})();
