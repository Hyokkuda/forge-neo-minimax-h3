(() => {
    if (window.h3neoMeterInstalled) return;
    window.h3neoMeterInstalled = true;
    let until = 0;
    document.addEventListener("click", event => {
        if (event.target.closest?.("#h3neo_generate, #h3neo_write")) until = Date.now() + 60000;
    }, true);
    setInterval(() => {
        const root = typeof gradioApp === "function" ? gradioApp() : document;
        const btn = root.querySelector("#h3neo_poll");
        if (!btn || !btn.getClientRects().length || document.hidden) return;
        const active = root.querySelector('#h3neo_live [data-active="1"]');
        if (active || root.querySelector("#h3neo_interrupt")?.getClientRects().length) until = Date.now() + 5000;
        if (Date.now() < until) (btn.querySelector("button") || btn).click();
    }, 2000);
})();

(() => {
    if (window.h3neoDownloadsInstalled) return;
    window.h3neoDownloadsInstalled = true;
    let until = 0;
    document.addEventListener("click", event => {
        if (event.target.closest?.("#h3neo_fetch")) until = Date.now() + 10000;
    }, true);
    setInterval(() => {
        const root = typeof gradioApp === "function" ? gradioApp() : document;
        const btn = root.querySelector("#h3neo_fetch_poll");
        if (!btn || !btn.getClientRects().length || document.hidden) return;
        const field = root.querySelector("#h3neo_transfer textarea, #h3neo_transfer input");
        if (field?.value.startsWith("↓")) until = Date.now() + 5000;
        if (Date.now() < until) (btn.querySelector("button") || btn).click();
    }, 2000);
})();
