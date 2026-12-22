(() => {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  let resolve;
  window.splashDone = new Promise(done=>{resolve=done;});
  function finish(){
    if(!canvas.isConnected) return;
    canvas.remove();
    resolve();
  }
  const canvas = document.createElement("canvas");
  canvas.width = 320;
  canvas.height = 180;
  canvas.setAttribute("aria-label", "Holy War");
  canvas.style.cssText = "position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#100e20;image-rendering:pixelated;z-index:2147483647";
  document.body.append(canvas);
  const c = canvas.getContext("2d");
  const gold = "#ffcf77", light = "#fff4cf";
  function box(x,y,w,h,color) {
    c.fillStyle = color;
    c.fillRect(Math.round(x),Math.round(y),w,h);
  }
  function card(x,y,side) {
    const ink = side < 0 ? "#882d45" : "#204576";
    box(x-22,y-32,44,64,"#080717");
    box(x-20,y-30,40,60,gold);
    box(x-18,y-28,36,56,ink);
    box(x-15,y-25,30,50,"#15142a");
    box(x-14,y-24,28,48,ink);
    for (const k of [-1,1]) box(x-2,y+k*20-2,4,4,gold);
    if (side < 0) {
      box(x-2,y-13,4,26,light);
      box(x-10,y-6,20,4,light);
    } else {
      for (let i=-11;i<=11;i++) {
        const r = Math.round(Math.sqrt(121-i*i));
        box(x-r,y+i,2*r+1,1,light);
        if (Math.abs(i)<10) box(x+5-Math.round(Math.sqrt(100-i*i)),y+i,17,1,ink);
      }
      box(x+5,y-3,2,7,gold);
      box(x+3,y-1,6,3,gold);
    }
  }
  const start = performance.now();
  function frame(now) {
    const t = now-start, hit = Math.max(0,t-550);
    if (t >= 1850 || !canvas.isConnected) return finish();
    box(0,0,320,180,"#100e20");
    for (let i=0;i<60;i++) box(i*73%320,i*i*7%127,1,1,"#a3866a");
    for (let i=0;i<40;i++) {
      const y = 138-18*Math.cos(i*1.7)-i*i%15;
      box(i*8,y,8,90,"#241c34");
      box(i*8+3,y+5,1,4,gold);
    }
    const gap = 21+155*Math.max(0,1-t/550)**2+15*(1-Math.exp(-hit/55));
    for (const side of [-1,1]) card(160+side*gap,68+side*3,side);
    if (hit) {
      for (let i=0;i<36;i++) {
        const r = Math.sqrt(hit)*(2+i%4);
        box(160+r*Math.cos(i*7),68+r*Math.sin(i*7)+hit*hit/22000,2,2,gold);
      }
      c.globalAlpha = Math.max(0,1-hit/110);
      box(0,0,320,180,light);
      c.globalAlpha = Math.min(1,hit/160);
      c.textAlign = "center";
      c.font = "bold 26px Georgia";
      c.fillStyle = "#080717";
      c.fillText("HOLY WAR",160,141);
      c.fillStyle = gold;
      c.fillText("HOLY WAR",160,139);
      c.globalAlpha = 1;
    }
    if(t>1610){
      c.globalAlpha=Math.min(1,(t-1610)/240);
      box(0,0,320,180,"#100e20");
      c.globalAlpha=1;
    }
    requestAnimationFrame(frame);
  }
  canvas.onclick = finish;
  setTimeout(finish,2200);
  requestAnimationFrame(frame);
})();
