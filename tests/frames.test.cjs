const test = require("node:test");
const assert = require("node:assert/strict");
const source = require("node:fs").readFileSync(__dirname + "/../web_concept/frames.js", "utf8");

for (const hz of [30, 60, 120, 144, 165, 240]) {
  test("Limite animazioni a " + hz + " Hz", () => {
    let next, draws = 0, updates = 0, finished = false;
    const events = {};
    class CSSAnimation {
      playState = "running";
      effect = {target:{isConnected:true}, getComputedTiming:()=>({endTime:1000})};
      get currentTime() { return 0; }
      set currentTime(value) { updates++; }
      pause() { this.playState = "paused"; }
      finish() { finished = true; }
    }
    const document = {timeline:{currentTime:0}, addEventListener:(key,fn)=>events[key]=fn};
    const frames = Function("document","requestAnimationFrame","CSSAnimation",source+";return gameFrames")(
      document, fn=>{assert.equal(next,undefined); next=fn;}, CSSAnimation);
    events.animationstart({target:{getAnimations:()=>[new CSSAnimation()]}});
    frames.animate({animate:()=>new CSSAnimation()}, [], 1000);
    frames.splash(function draw(now) {
      if (now < 1000) { draws++; frames.splash(draw); }
    });
    for (let i=0; i<=hz; i++) {
      const callback = next;
      next = undefined;
      callback(i*1000/hz);
    }
    assert.equal(draws, Math.min(60,hz));
    assert.equal(updates, 2*draws);
    assert.ok(finished);
    assert.equal(next, undefined);
  });
}
