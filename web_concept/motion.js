// Coordinates are viewport pixels, even when the table uses CSS zoom.
const duelMotion = (() => {
  const running = new Set();
  let until = 0;
  function play(node, frames, duration, delay=0, cleanup=()=>{}) {
    const animation=node.animate(frames,{duration,delay,fill:"backwards",easing:"ease-in-out"});
    running.add(animation);
    const done=()=>{running.delete(animation);cleanup();};
    animation.finished.then(done,done);
  }
  function stop(){
    for(const animation of running) animation.cancel();
    until=0;
  }
  function ghost(card, rect) {
    const layer=document.createElement("div");
    layer.className="flight-layer board";
    layer.inert=true;
    layer.setAttribute("aria-hidden","true");
    const copy=card.cloneNode(true);
    copy.removeAttribute("data-uid");
    copy.removeAttribute("id");
    copy.classList.add("flying-card");
    layer.append(copy);
    const zoom=Number($(".app-shell").style.zoom)||1;
    Object.assign(layer.style,{left:rect.left+"px",top:rect.top+"px",width:rect.width/zoom+"px",height:rect.height/zoom+"px",transform:"scale("+zoom+")"});
    document.body.append(layer);
    return layer;
  }
  function delta(a,b,factor=1){
    const dx=b.left-a.left+(b.width-a.width)/2, dy=b.top-a.top+(b.height-a.height)/2;
    return dx*factor+"px "+dy*factor+"px";
  }
  function run(previous,game,before,after){
    const skip=new Set();
    const fresh=previous?.match_id!==game.match_id;
    if(fresh || reduceMotion() || previous?.viewer_index!==game.viewer_index){
      stop();
      if(reduceMotion() || !fresh || !game.preparation) return skip;
    }
    const last=fresh?Infinity:previous.events?.at(-1)?.seq||0;
    let delay=0;
    for(const e of game.events.filter(e=>e.seq>last && e.kind==="attack")){
      const source=before.get(e.uid)||after.get(e.uid);
      const victim=before.get(e.target)||after.get(e.target);
      const dest=e.target ? victim?.rect : $(e.actor===game.viewer_index?".opponent-summary .avatar":".own-summary .avatar").getBoundingClientRect();
      if(!source || !dest) continue;
      const rect=source.rect;
      const card=ghost(source.node,rect);
      const target=after.get(e.target)?.node;
      const attacker=after.get(e.uid)?.node;
      skip.add(e.uid);
      if(e.target) skip.add(e.target);
      if(attacker) play(attacker,[{opacity:0},{opacity:0}],640,delay);
      play(card,[
        {translate:"0 0"},{translate:delta(rect,dest,-.08),scale:1.13,offset:.24},
        {translate:delta(rect,dest,.93),scale:1.06,filter:"brightness(1.7)",offset:.54},
        {translate:delta(rect,dest,.83),offset:.63},
        {translate:attacker?"0 0":delta(rect,dest,.72),opacity:attacker?1:0}
      ],650,delay,()=>card.remove());
      if(victim && !target){
        const lost=ghost(victim.node,victim.rect);
        lost.style.zIndex=49;
        play(lost,[{opacity:1,filter:"brightness(2)"},{opacity:0,translate:"0 -20px",scale:.65}],280,delay+340,()=>lost.remove());
      } else {
        const hit=target||$(e.actor===game.viewer_index?".opponent-summary":".own-summary");
        play(hit,[{translate:"0 0"},{translate:"-7px 0",filter:"brightness(2)"},{translate:"6px 0"},{translate:"0 0"}],250,delay+320);
      }
      delay+=680;
      until=performance.now()+delay;
    }
    for(const [side,p] of game.players.entries()){
      const old=fresh?{}:previous.players[side];
      if(p.field_hidden || old.field_hidden) continue;
      const added=side ? [...document.querySelectorAll(".enemy-hand .card-back")].reverse() :
        p.hand.filter(h=>fresh || !before.has(h.uid)).reverse().map(h=>after.get(h.uid)?.node);
      let i=0;
      for(const zone of ["deck","graveyard"]){
        const count=fresh ? (zone==="deck"?added.length:0) : (p.draw_counts?.[zone]||0)-(old.draw_counts?.[zone]||0);
        const pile=document.querySelectorAll(".zone-stack")[side?0:1].children[zone==="deck"?0:1];
        for(let j=0;j<count && i<10;j++,i++){
          const start=pile.querySelector(".pile-face").getBoundingClientRect();
          const node=added[i];
          const end=(node||$(side?".enemy-hand":".hand-cards")).getBoundingClientRect();
          const back=document.createElement("div");
          back.className="card-back";
          const flying=ghost(back,start);
          const wait=delay+i*90;
          play(flying,[{opacity:0},{opacity:1,offset:.08},{translate:delta(start,end,.55),scale:1.45,rotate:"-12deg",offset:.55},
            {translate:delta(start,end),scale:side?1:1.65,opacity:0}],490,wait,()=>flying.remove());
          if(node && !side){
            skip.add(node.dataset.uid);
            play(node,[{opacity:0,scale:.7},{opacity:1,scale:1}],180,wait+370);
          }
        }
      }
    }
    return skip;
  }
  return {run,stop,remaining:()=>Math.max(0,until-performance.now())};
})();
