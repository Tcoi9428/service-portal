(() => {
    const hero = document.querySelector("[data-parallax-hero]");
    const motionDisabled = window.matchMedia("(prefers-reduced-motion: reduce), (max-width: 768px)");

    if (!hero || motionDisabled.matches) {
        return;
    }

    let frameRequested = false;

    const update = () => {
        const rect = hero.getBoundingClientRect();
        const scrollInsideHero = Math.max(0, -rect.top);
        const offset = Math.min(48, scrollInsideHero * 0.12);
        hero.style.setProperty("--parallax-offset", `${offset}px`);
        frameRequested = false;
    };

    const requestUpdate = () => {
        if (!frameRequested) {
            window.requestAnimationFrame(update);
            frameRequested = true;
        }
    };

    update();
    window.addEventListener("scroll", requestUpdate, { passive: true });
})();
