const menuMusic = (() => {
  const track = new Audio();
  track.loop = true;
  track.volume = 0;
  let level = 0.5;
  let ready = false;
  let inMenu = true;
  let timer;
  let musicUrl;
  let position = 0;

  function stop() {
    clearInterval(timer);
    track.muted = true;
    track.volume = 0;
    track.pause();
    if (track.hasAttribute("src")) {
      position = track.currentTime;
      track.removeAttribute("src");
      track.load();
    }
  }

  function play() {
    if (!ready || !musicUrl || !inMenu || !track.paused) return;
    if (!track.hasAttribute("src")) {
      track.src = musicUrl;
      track.currentTime = position;
    }
    track.muted = false;
    track.play().catch(error => {
      if (error.name !== "NotAllowedError" && error.name !== "AbortError")
        console.warn("Musica non disponibile", error);
    });
  }
  // Browsers may require a gesture even when the desktop app allows autoplay.
  window.addEventListener("pointerdown", play);
  window.addEventListener("keydown", play);

  // The local HTTP server lacks byte ranges. A blob makes loop seeks reliable.
  fetch("Frostbound Ritual.mp3").then(response => {
    if (!response.ok) throw new Error(response.statusText);
    return response.blob();
  }).then(blob => {
    musicUrl = URL.createObjectURL(blob);
    play();
  }).catch(error => console.warn("Musica non disponibile", error));

  const options = fetch("/api/options").then(response => response.json()).then(data => {
    ready = true;
    level = (data.bgm ?? 50) / 100;
    if (inMenu) track.volume = level;
    play();
    return data;
  });

  return {
    options,
    volume(percent) {
      level = percent / 100;
      if (inMenu) track.volume = level;
    },
    resume() {
      if (document.querySelector(".app-shell")?.hidden === false) return;
      clearInterval(timer);
      inMenu = true;
      if (ready) track.volume = level;
      play();
    },
    fadeOut() {
      if (!inMenu) return;
      inMenu = false;
      if (track.paused) return stop();
      const start = performance.now();
      const initial = track.volume;
      timer = setInterval(() => {
        const remaining = Math.max(0, 1 - (performance.now() - start) / 1200);
        track.volume = initial * remaining;
        if (!remaining) stop();
      }, 20);
    },
  };
})();
