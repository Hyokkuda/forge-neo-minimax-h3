// Forge may apply ui-config.json after the extension constructs the dropdowns.
// Use the same server callback as manual restore once per mounted model panel.
(() => {
    if (window.h3neoRestoreInstalled) return;
    window.h3neoRestoreInstalled = true;
    const done = new WeakSet();
    const root = () => typeof gradioApp === 'function' ? gradioApp() : document;

    function check() {
        const app = root();
        const panel = app.querySelector('#h3neo_setup');
        if (!panel || done.has(panel)) return;
        const control = panel.querySelector('#h3neo_restore');
        const button = control?.querySelector('button') || control;
        if (!button || button.disabled || !panel.querySelector('#h3neo_model_8')) return;
        done.add(panel);
        // Do not replace selections if the user starts editing during startup.
        let edited = false;
        const touched = () => { edited = true; };
        for (const name of ['pointerdown','keydown']) panel.addEventListener(name,touched,true);
        setTimeout(() => {
            for (const name of ['pointerdown','keydown']) panel.removeEventListener(name,touched,true);
            if (!edited && panel.isConnected && button.isConnected && !button.disabled) button.click();
        }, 450);
    }
    if (typeof onUiLoaded === 'function') onUiLoaded(check);
    setInterval(check, 900);
})();
