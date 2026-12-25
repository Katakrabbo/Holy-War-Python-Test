const gameFrames = (() => {
  const fps = 60;
  const active = new Map();
  let pending = false;
  let lastFrame = -1;
  let draw;

  function schedule() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(tick);
  }

  function tick(now) {
    pending = false;
    // Use absolute time so skipped refreshes never slow down a duel.
    const frame = Math.floor(now * fps / 1000 + 1e-9);
    if (frame === lastFrame) return schedule();
    lastFrame = frame;
    for (const [animation, start] of active) {
      if (!animation.effect?.target?.isConnected || animation.playState === "idle") {
        active.delete(animation);
        if (animation.playState !== "idle") animation.cancel();
        continue;
      }
      const elapsed = Math.max(0, now - start);
      if (elapsed >= animation.effect.getComputedTiming().endTime) {
        active.delete(animation);
        animation.finish();
      } else {
        animation.currentTime = elapsed;
      }
    }
    const callback = draw;
    draw = undefined;
    callback?.(now);
    if (active.size) schedule();
  }

  function track(animation) {
    if (active.has(animation) || animation.playState !== "running") return;
    const start = (document.timeline.currentTime ?? performance.now()) - animation.currentTime;
    animation.pause();
    active.set(animation, start);
    schedule();
  }

  function trackCSS(event) {
    for (const animation of event.target.getAnimations()) {
      if (animation instanceof CSSAnimation || animation instanceof CSSTransition) track(animation);
    }
  }
  document.addEventListener("animationstart", trackCSS, true);
  document.addEventListener("transitionrun", trackCSS, true);

  return {
    splash(callback) { draw = callback; schedule(); },
    animate(node, frames, options) {
      const animation = node.animate(frames, options);
      track(animation);
      return animation;
    }
  };
})();
