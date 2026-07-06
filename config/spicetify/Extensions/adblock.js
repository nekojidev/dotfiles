// Spicetify AdBlock — skips audio/video ads and clears ad UI
(function adblock() {
    const { Player, Platform } = Spicetify;
    if (!Player || !Platform) {
        setTimeout(adblock, 300);
        return;
    }

    // Skip ad tracks as soon as they start
    Player.addEventListener("songchange", () => {
        const data = Player.data;
        if (!data) return;

        const isAd =
            data.isPaused === false &&
            (data.track?.metadata?.["ad.id"] ||
                data.track?.uri?.startsWith("spotify:ad:") ||
                data.track?.provider === "ad");

        if (isAd) {
            Player.next();
        }
    });

    // Also catch mid-session ad insertions via position changes
    Player.addEventListener("onprogress", () => {
        const data = Player.data;
        if (!data) return;
        if (
            data.track?.uri?.startsWith("spotify:ad:") ||
            data.track?.metadata?.["ad.id"]
        ) {
            Player.next();
        }
    });

    // Hide ad banners / sponsored UI elements
    const adSelectors = [
        "[data-testid='advertisement']",
        "[aria-label='Advertisement']",
        ".WiPggcPDzbwGxoxwLWFf",   // sponsored label
        "[data-testid='sponsored-label']",
        ".Root__ad-slot",
    ];

    const removeAdUI = () => {
        adSelectors.forEach((sel) => {
            document.querySelectorAll(sel).forEach((el) => el.remove());
        });
    };

    // Run on DOM mutations
    const observer = new MutationObserver(removeAdUI);
    observer.observe(document.body, { childList: true, subtree: true });

    removeAdUI();
})();
