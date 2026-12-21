// A static, low-resolution landscape. Redraw only when the viewport changes.
(() => {
  const canvas = document.querySelector("#citadel");
  const ctx = canvas.getContext("2d");
  function paint() {
    const w = canvas.width = Math.round(240 * innerWidth / innerHeight);
    canvas.height = 240;
    let seed = 43;
    const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    function rect(x,y,width,height,color) {
      ctx.fillStyle = color;
      ctx.fillRect(Math.floor(x),Math.floor(y),width,height);
    }
    const x = Math.floor(w * .73);
    const sky = ctx.createRadialGradient(x,105,5,x,105,193);
    ["#f5c990","#ad7274","#504567","#243052","#10172d","#080e1b"]
      .forEach((color,i) => sky.addColorStop(i/5,color));
    rect(0,0,w,240,sky);
    for(let i=0;i<230;i++) rect(random()*w,random()*124,1,1,"#fff4c980");
    for(const radius of [49,43,35]) {
      ctx.beginPath();
      ctx.arc(x,85,radius,0,Math.PI*2);
      ctx.strokeStyle = "#ffda9377";
      ctx.stroke();
    }
    for(let i=-31;i<=31;i++) {
      const r = Math.round(Math.sqrt(961-i*i));
      rect(x-r,85+i,2*r,1,"#ffe6b0");
    }
    for(let i=0;i<115;i++) rect(random()*w,65+random()*84,5+Math.floor(random()*55),1,"#ffe5b22b");
    function ridge(base,amplitude,color) {
      let noise=0;
      for(let i=0;i<w;i++) {
        noise = noise*.92 + random()*4-2;
        rect(i,base+amplitude*Math.cos((i-x)/27)+noise,1,180,color);
      }
    }
    ridge(139,23,"#494061");
    ridge(160,27,"#292d4b");
    const ink="#12192f";
    function tower(offset,top,r) {
      const mid=x+offset;
      rect(mid-r,top,2*r+1,158-top,ink);
      rect(mid-r-1,top,2*r+3,2,ink);
      for(let i=0;i<r;i++) rect(mid-i,top-(r-i)*3,2*i+1,(r-i)*3,ink);
      rect(mid,top-r*3-6,1,9,ink);
      for(let j=top+5;j<146;j+=9)
        for(let i=1-r;i<r;i+=3)
          rect(mid+i,j,1,3,random()>.6?"#ffd393":"#322d49");
    }
    for(const t of [[-39,133,4],[36,126,4],[-25,112,5],[21,105,5],[-11,92,4],[10,87,4],[0,77,8]]) tower(...t);
    for(let i=-59;i<=59;i++) rect(x+i,128+Math.abs(i)*.4+random()*5,1,110,ink);
    rect(x-4,120,9,14,"#ffcc89");
    rect(x-2,117,5,4,"#ffcc89");
    for(let i=0;i<70;i++) {
      const r=4+Math.floor(i*.38);
      rect(x-r,134+i,r*2,1,"#524055");
      rect(x-r,134+i,r*2,1,i%3?"#312d45":"#93615d");
    }
    ridge(179,34,"#090f20");
    for(let i=0;i<95;i++) {
      const px=random()*w;
      if(Math.abs(px-x)<54) continue;
      const h=Math.floor(random()*48+12);
      for(let j=0;j<h;j++) {
        const r=Math.floor(j*.16*random());
        rect(px-r,191-h+j,r*2+1,1,"#090f20");
      }
    }
    for(let i=0;i<75;i++) rect(random()*w,145+random()*95,1,1,"#ffc77499");
  }
  paint();
  window.addEventListener("resize",paint);
})();
