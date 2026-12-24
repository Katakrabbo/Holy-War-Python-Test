// Pixel landscapes. Cache the painted scenery and composite only the moving details.
(() => {
  const view = document.querySelector("#citadel");
  const preview = document.querySelector("#sky-preview");
  const table = document.querySelector(".app-shell");
  const options = document.querySelector("#options-dialog");
  const root = document.documentElement;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const choices = [...document.querySelector("#pref-background").options].map(o=>o.value).filter(v=>v!=="random");
  const surprise = choices[Math.floor(Math.random()*choices.length)];
  const original = document.createElement("canvas");
  const base = document.createElement("canvas");
  const out = view.getContext("2d");
  let c, w, x, scene, seed, timer, motes;
  const {sin,cos,round,PI} = Math;
  const rand = () => (seed=seed*16807%2147483647)/2147483647;
  function box(a,b,l,h,color) {
    c.fillStyle=color;
    c.fillRect(round(a),round(b),round(l),round(h));
  }
  function orb(a,b,r,color) {
    for(let i=-r;i<=r;i++){
      const n=round(Math.sqrt(r*r-i*i));
      box(a-n,b+i,2*n+1,1,color);
    }
  }
  function glow(a,b,r,color) {
    const light=c.createRadialGradient(a,b,0,a,b,r);
    light.addColorStop(0,color);
    light.addColorStop(1,color.slice(0,7)+"00");
    box(a-r,b-r,2*r,2*r,light);
  }
  const palettes = {
    abbey:["#281d44","#dc6862","#ffdc89","#251c35"],
    fjord:["#051533","#14788e","#cceafa","#0a1a34"],
    tree:["#081837","#196762","#ffcf7e","#071e29"],
    sand:["#462341","#ed7745","#ffe492","#442033"],
    abyss:["#040517","#381551","#d76498","#0b071d"],
    maya:["#140e2d","#9f2542","#ffa457","#160e25"],
    mist:["#234361","#81afa3","#fff0c1","#102639"],
    olympus:["#182558","#527ec0","#ffe7a2","#141e40"],
    torii:["#401939","#cf5873","#fff0c3","#250f2b"],
    ziggurat:["#101039","#553e90","#ffc562","#191433"],
    lotus:["#460f47","#e55749","#ffdf66","#351430"]
  };
  function paint() {
    c=base.getContext("2d");
    seed=71;
    if(scene==="citadel") return c.drawImage(original,0,0);
    const [high,mid,low,ink]=palettes[scene];
    const sky=c.createLinearGradient(0,0,0,183);
    [high,mid,low].forEach((v,i)=>sky.addColorStop(i/2,v));
    box(0,0,w,240,sky);
    for(let i=0;i<w;i++) box(rand()*w,rand()*100,1,1,"#ffffff66");
    const sun=scene==="sand"?62:scene==="abyss"?89:74;
    glow(x,sun,98,low);
    orb(x,sun,scene==="sand"?41:32,low);
    if(scene==="maya" || scene==="abyss") orb(x+1,sun-1,31,high);
    for(let i=0;i<165;i++) {
      const a=rand()*w,b=rand()*125+24;
      for(let j=0;j<5;j++) box(a+rand()*22,b+j,rand()*36,1,"#fff4d519");
    }
    function ridge(y,h,color,snow=false) {
      let noise=0;
      for(let i=0;i<w;i++){
        noise=noise*.91+rand()*3-1.5;
        const v=sin(i*.048+y)*.46+cos(i*.11)*.19+sin(i*.022)*.34;
        const top=y+v*h+noise;
        box(i,top,1,240,color);
        if(snow && v<-.21) box(i,top,1,(-v-.2)*25+rand()*5,"#d1ebfaad");
      }
    }
    ridge(139,scene==="mist"?75:39,high+"82",scene==="fjord");
    ridge(160,34,ink+"ae",scene==="fjord");
    function tower(a,b,r) {
      box(a-r,b,2*r+1,190-b,ink);
      for(const side of [-1,1]) box(a+side*r,b,1,171-b,mid);
      for(let i=0;i<r*3;i++) box(a-round(i/3),b-r*3+i,1+2*round(i/3),1,ink);
      for(let j=-1;j<=1;j++) box(a+j*4,b+5+Math.abs(j)*3,1,13,low);
      box(a,b-r*3-8,1,10,ink);
      box(a-3,b-r*3-5,7,1,ink);
      for(let i=0;i<3;i++) box(a-r-2,b+23+i*14,2*r+5,2,ink);
    }
    if(scene==="olympus"){
      for(let j=0;j<6;j++){
        const a=x-40+j*16;
        box(a-4,106,9,66,ink);
        box(a-3,111,1,53,mid);
        for(const y of [106,165]) box(a-6,y,13,4,ink);
      }
      for(let i=-54;i<=54;i++){
        const h=round(Math.abs(i)*.45);
        box(x+i,75+h,1,31-h,ink);
        if(h<20) box(x+i,80+h,1,1,mid);
      }
      box(x-54,101,109,1,mid);
      for(let j=0;j<5;j++) box(x-50-j*3,169+j*4,101+j*6,4,j%2?high:ink);
    }
    if(scene==="torii"){
      for(const s of [-1,1]){
        for(let j=0;j<100;j++){
          const a=x+s*(32+j*.055);
          box(a-5,83+j,11,1,ink);
          box(a-s*3,83+j,2,1,"#b43131");
        }
        for(let j=1;j<=3;j++) box(x+s*j*8,121-j*j,2,7,low);
      }
      for(let i=-57;i<=57;i++){
        const y=77-i*i*.0035;
        box(x+i,y,1,9,ink);
        box(x+i,y+8,1,2,"#b43131");
        if(Math.abs(i)<32) box(x+i,120-i*i*.014,1,2,ink);
      }
      box(x-46,99,93,6,ink);
      box(x-5,85,11,17,ink);
      box(x-2,89,5,8,low);
    }
    if(scene==="ziggurat"){
      orb(x+9,66,29,high);
      for(let j=0;j<4;j++) {
        const a=x-9+j*6;
        box(a,87,4,10,ink);
        box(a,87,4,1,low);
      }
      for(let j=0;j<4;j++){
        const r=18+j*14,y=96+j*21;
        box(x-r,y,2*r+1,24,ink);
        box(x-r,y,2*r+1,2,low);
        for(let a=5;a<r;a+=7) for(const s of [-1,1]) box(x+s*a,y+5,3,14,mid);
      }
      for(let j=0;j<80;j++){
        const r=4+round(j*.19);
        box(x-r,110+j,2*r+1,1,j%4?ink:mid);
        for(const s of [-1,1]) box(x+s*r,110+j,1,1,low);
      }
      box(x-4,102,9,12,low);
    }
    if(scene==="lotus"){
      for(const j of [-2,2,-1,1,0]){
        const a=x+j*23,y=64+Math.abs(j)*22;
        box(a,y-13,1,16,ink);
        orb(a,y-2,3,ink);
        for(let k=0;k<69;k++){
          const r=round((4+17*Math.sin(k*.022)**2)*(j ? .68 : 1));
          box(a-r,y+k,r*2+1,1,ink);
          if(k%10===8) box(a-r-2,y+k,2*r+5,2,ink);
        }
        box(a-12,y+65,25,121-y,ink);
        for(let k=-1;k<=1;k++) box(a+k*7,y+69,2,10,low);
      }
      orb(x,145,7,low);
      box(x-7,145,15,32,low);
    }
    if(scene==="abbey"){
      box(x-61,154,123,40,ink);
      for(const side of [-1,1]) for(let i=0;i<3;i++) tower(x+side*(21+i*16),76+i*26,8);
      tower(x,99,15);
      orb(x,119,13,ink);
      orb(x,119,10,mid);
      for(let i=0;i<10;i++) orb(x+6*cos(i*.628),119+6*sin(i*.628),2,low);
      orb(x,119,3,low);
      for(let j=-1;j<=1;j++) box(x+j*9-2,142,5,21,low);
    }
    if(scene==="fjord"){
      box(x-41,137,83,48,ink);
      for(let i=0;i<53;i++){
        const r=round(i*.96);
        box(x-r,89+i,2*r+1,1,ink);
        for(const side of [-1,1]) box(x+side*r,89+i,2,2,mid);
      }
      for(const side of [-1,1]){
        for(let i=0;i<18;i++) orb(x+side*i,90-i,1,ink);
        for(let i=0;i<3;i++) box(x+side*(15+i*9),145,3,14,low);
      }
      box(x-6,139,13,31,low);
      box(x,139,1,31,ink);
      orb(x,121,7,mid);
      orb(x,121,5,ink);
      for(let i=-4;i<=4;i++) box(x+i,121-Math.abs(i),1,6,low);
    }
    if(scene==="mist"){
      box(x-24,165,49,22,ink);
      box(x,62,1,105,ink);
      for(let j=0;j<5;j++){
        const b=83+j*16,r=14+j*4;
        box(x-r+6,b,2*r-11,23,ink);
        for(let i=-r;i<=r;i++){
          const k=Math.abs(i/r);
          box(x+i,b+13*Math.sqrt(k)-5*k**7,1,4+8*(1-k),ink);
          if(i%5===0 && Math.abs(i)<r-6) box(x+i,b+12,2,4,"#ffe69c");
        }
      }
    }
    if(scene==="sand" || scene==="maya"){
      const steps=scene==="maya";
      function pyramid(a,b,h) {
        for(let i=0;i<h;i++){
          const r=steps?15+Math.floor(i/8)*6:i*1.14;
          box(a-r,b+i,r*2+1,1,ink);
          box(a-r,b+i,r*.69,1,i%8===0?"#bc6040":"#803937");
          if(steps) box(a-i*.13,b+i,5+i*.24,1,i%3?"#472134":"#b65645");
          for(let j=0;j<6;j++) box(a-r+rand()*r*2,b+i,2,1,"#ffa34d22");
        }
      }
      if(steps){
        box(x-12,96,25,22,ink);
        box(x-15,95,31,4,ink);
        box(x-3,102,7,12,low);
      } else pyramid(x-87,128,56);
      pyramid(x,steps?114:83,steps?73:104);
      for(const side of [-1,1]){
        const a=x+side*77;
        box(a-4,120,9,75,ink);
        for(let j=0;j<10;j++) box(a-j*.45,110+j,1+j*.9,1,ink);
        for(let j=0;j<8;j++) box(a-1,128+j*5,j%3+1,2,mid);
      }
    }
    if(scene==="tree"){
      function grow(a,b,angle,length,d){
        for(let i=0;i<length;i++){
          angle+=rand()*.22-.11;
          a+=sin(angle); b-=cos(angle);
          orb(a,b,d+1,ink);
          box(a+d,b,1,1,"#d4985566");
        }
        if(d){
          for(const side of [-1,1]) grow(a,b,angle+side*(.32+rand()*.54),length*.73,d-1);
        } else {
          orb(a,b,12,"#10403e");
          for(let i=0;i<65;i++) box(a+rand()*22-11,b+rand()*16-12,3,2,i%3?"#257b62":"#8bbf7466");
          box(a,b,1,rand()*25,"#7affbc66");
          orb(a,b,1,low);
        }
      }
      grow(x,181,0,41,6);
    }
    if(scene==="abyss"){
      for(let j=0;j<3200;j++){
        const a=rand()*PI*2,r=38+rand()**2*60;
        box(x+cos(a)*r,89+sin(a)*r,1,1,j%5?"#cc74ff44":"#89f5ff99");
      }
      for(const side of [-1,1]) for(let j=0;j<4;j++){
        const a=x+side*(48+17*j),b=90+26*sin(j*4);
        for(let i=0;i<41;i++) box(a-6+i*.15,b+i,13-i*.3,1,ink);
        box(a-4,b+1,1,12,"#ca83ff");
      }
    }
    ridge(192,24,ink);
    for(let i=-47;i<=47;i++) box(x+i,170+Math.abs(i)*.27,1,64,ink);
    if(scene==="abbey"){
      // A continuous stone terrace beneath both outer buttresses.
      for(let i=0;i<45;i++) box(x-64-i,181+i,129+i*2,1,i===0 || i===5?mid:ink);
      for(let i=0;i<23;i++) box(x-9-i,171+i*2,19+i*2,1,i<12?mid:"#844258");
      for(const side of [-1,1]) for(let i=0;i<6;i++) box(x+side*(36+i*5),190,2,12,high);
    }
    const forest="#070e1c";
    if(scene!=="sand") for(let j=0;j<190;j++){
      const a=rand()*w,b=220-rand()*Math.min(135,Math.abs(a-x)*.69);
      if(Math.abs(a-x)<(["abbey","olympus","ziggurat","lotus","torii"].includes(scene)?67:50)) continue;
      if(scene==="torii"){
        const lean=rand()*18-9;
        for(let i=0;i<240-b;i++) box(a+lean*sin(i*.04),b+i,2+i*.024,1,forest);
        for(const s of [-1,1]) for(let i=0;i<21;i++) box(a+lean*sin(.8)+s*i,b+22-i,2,3,forest);
        for(let i=0;i<9;i++){
          const dx=rand()*38-19;
          orb(a+dx,b+rand()*12+Math.abs(dx)*.26,9,rand()<.5?"#692345":"#923956");
          orb(a+dx,b+rand()*5,4,"#bf5674");
        }
        continue;
      }
      box(a,b,2,240-b,forest);
      if(scene==="ziggurat" || scene==="lotus"){
        for(let i=-17;i<=17;i++) box(a+i,b+i*i*.04,1,2+rand()*4,forest);
      } else if(scene==="maya"){
        for(let i=-20;i<=20;i++) box(a+i,b+i*i*.036,1,3+rand()*5,forest);
      } else if(scene==="tree" || scene==="mist"){
        const flat=scene==="mist";
        for(let i=0;i<4;i++) orb(a+rand()*20-10,b+i*(flat?6:3),flat?5:10,forest);
      } else if(scene==="abyss"){
        for(let i=0;i<58;i++) box(a-i*.16,b+i,1+i*.22,1,forest);
      } else if(scene==="abbey" || scene==="olympus"){
        for(let i=0;i<60;i++) box(a-3*sin(i*.052),b+i,1+6*sin(i*.052),1,forest);
      } else {
        for(let i=0;i<72;i++){
          const r=(i%16)*.28+i*.064;
          box(a-r,b+i,2*r+1,1,forest);
        }
      }
    }
    ridge(217,19,"#070b17");
    if(scene==="lotus"){
      box(0,187,w,53,ink);
      for(let j=0;j<470;j++) box(rand()*w,188+rand()*52,rand()*17,1,mid+"55");
    }
    for(let j=0;j<w*15;j++) box(rand()*w,rand()*240,1,1,"#00001813");
  }

  function frame(t){
    c=out;
    c.drawImage(base,0,0);
    if(scene==="citadel") return;
    const light=palettes[scene][2];
    if(scene==="abyss"){
      for(const side of [-1,1]) for(let j=0;j<3;j++){
        for(let i=0;i<155;i++){
          const a=i*.032+t*.3+j;
          const px=x+side*(41+j*22+20*sin(a)+Math.max(0,i-123)*cos(a*2));
          const py=212-i+j*19+Math.max(0,i-123)*sin(a*2);
          const r=round((155-i)*.084);
          orb(px,py,r,"#09051a");
          if(i%4===0) box(px-side*r,py,2,1,"#d482ec");
        }
      }
      const blink=Math.min(1,Math.abs(sin(t*.45+1))*12);
      glow(x,89,44,"#bd44ec88");
      for(let i=-28;i<=28;i++){
        const h=round((1-(i/28)**2)*13*blink);
        box(x+i,89-h,1,2*h+1,Math.abs(i)<3?"#140e34":Math.abs(i)<11?"#40cec9":"#ffdeb9");
      }
    }
    if(scene==="fjord") for(let i=0;i<w;i++){
      const b=49+15*sin(i*.025+t*.4)+6*sin(i*.08+t);
      const curtain=c.createLinearGradient(0,b-49,0,b);
      curtain.addColorStop(0,"#59ffcd00");
      curtain.addColorStop(1,"#59ffcd88");
      box(i,b-49,1,49,curtain);
    }
    if(scene==="abbey") glow(x,119,23+5*sin(t),"#ffd36b99");
    if(scene==="mist") for(let i=0;i<9;i++) box((t*4+i*97)%(w+100)-100,115+i*10,100,2,"#ffffff26");
    if(scene==="lotus") for(let i=0;i<26;i++){
      const r=7+i*.85+5*sin(t*2+i);
      box(x-r+4*sin(i*7+t),188+i*2,r*2,1,i%3?light:palettes.lotus[1]);
    }
    const snow=scene==="fjord", dust=scene==="sand", petals=scene==="torii";
    for(const [a,b,k] of motes){
      const px=(a+t*k*(dust?16:2))%w;
      const py=(b+240+(petals?9:snow?6:dust?-1:-4)*k*t%240)%240;
      c.globalAlpha=.55+.43*sin(t*k+a);
      if(scene==="tree") glow(px,py,4,"#beff90");
      if(petals) box(px+6*sin(t*k+b),py,2,1,"#ffb8cb");
      else box(px,py,dust?4:1,1,snow?"#ffffff":light);
    }
    c.globalAlpha=1;
  }
  function refresh(){
    clearTimeout(timer);
    const selected=root.dataset.background==="random"?surprise:root.dataset.background;
    if(scene!==selected){
      scene=selected;
      paint();
      motes=Array.from({length:100},()=>[rand()*w,rand()*240,.4+rand()]);
    }
    const animate=scene!=="citadel" && !reduced.matches && root.dataset.motion!=="reduced";
    frame(animate?performance.now()/1000:0);
    if(options.open) preview.getContext("2d").drawImage(view,0,0);
    if(animate && !document.hidden && table.hidden) timer=setTimeout(refresh,80);
  }
  function resize(){
    w=original.width=base.width=preview.width=view.width;
    original.height=base.height=preview.height=240;
    original.getContext("2d").drawImage(view,0,0);
    x=round(w*.72);
    scene=null;
    refresh();
  }
  const observer=new MutationObserver(refresh);
  observer.observe(root,{attributeFilter:["data-background","data-motion"]});
  observer.observe(table,{attributeFilter:["hidden"]});
  observer.observe(options,{attributeFilter:["open"]});
  reduced.addEventListener("change",refresh);
  document.addEventListener("visibilitychange",refresh);
  // citadel.js paints the original before this resize handler runs.
  window.addEventListener("resize",resize);
  resize();
})();
