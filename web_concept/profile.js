const profiles=(()=>{
  // Original circular seals, two per tradition and one shared by all.
  const art=[
    ["Cristianesimo","Serafino","#81393c","#ffda86","M50 75 37 46 50 32 63 46Z M37 50 11 31 19 52 41 61 19 56 33 70 46 75 M63 50 89 31 81 52 59 61 81 56 67 70 54 75 M36 26Q50 17 64 26Q50 33 36 26Z"],
    ["Cristianesimo","Vespri","#443581","#f8bda2","M45 18H55V35H73V45H55V80L50 85 45 80V45H27V35H45Z M30 27 38 32 M70 27 62 32 M23 64 36 53 M77 64 64 53"],
    ["Mitologia Norrena","Corvo","#175077","#abeaff","M15 66 40 36 58 26 70 30 85 44 66 41 60 58 33 78 46 53Z M52 36 60 34 56 40Z M18 73 32 68 27 78Z"],
    ["Mitologia Norrena","Elmo del gelo","#314458","#f0e4bc","M25 51 12 34 16 17 30 34 39 36 M75 51 88 34 84 17 70 34 61 36 M26 55Q50 2 74 55L68 78 57 70 70 54 55 58 50 84 45 58 30 54 43 70 32 78Z M50 23V50"],
    ["Animismo","Cervo sacro","#145841","#d5ff90","M41 49 23 39 17 21 28 32 32 15 34 36 46 44 M59 49 77 39 83 21 72 32 68 15 66 36 54 44 M38 45 50 39 62 45 77 44 65 56 55 79H45L35 56 23 44Z M39 52 46 57 M61 52 54 57 M46 71H54"],
    ["Animismo","Seme ancestrale","#2a665d","#aaffcb","M50 86V44 M50 67Q15 66 17 38Q48 38 50 67 M50 55Q85 54 82 27Q53 28 50 55 M50 44Q30 28 50 12Q70 28 50 44 M30 82 50 73 70 82"],
    ["Egiziane","Occhio solare","#17496a","#ffd268","M13 46Q48 13 87 46Q50 72 13 46Z M40 39A11 11 0 1 0 60 39A11 11 0 1 0 40 39 M34 56V78L42 61 M54 60Q65 82 78 64Q74 55 69 66 M18 32Q39 8 79 31"],
    ["Egiziane","Sciacallo","#563352","#ffc770","M30 43 24 12 42 36 58 36 76 12 70 43 79 75 60 64 54 82H46L40 64 21 75Z M34 46 46 52 39 53Z M66 46 54 52 61 53Z M45 69H55"],
    ["Ph-DakGaph","Osservatore","#512280","#61ffec","M14 42Q50 4 86 42Q50 80 14 42Z M50 22Q30 42 50 60Q70 42 50 22 M50 32V50 M30 55Q5 78 37 78Q20 73 37 60 M70 55Q95 78 63 78Q80 73 63 60 M44 62 50 88 56 62"],
    ["Ph-DakGaph","Varco","#432154","#ff93d6","M50 13 55 27 68 18 67 34 85 33 73 47 88 55 69 60 74 78 57 70 50 89 43 70 26 78 31 60 12 55 27 47 15 33 33 34 32 18 45 27Z M27 50Q47 15 68 40T39 64Q26 45 48 40T52 55L46 49"],
    ["Ombre Maya","Giaguaro","#783925","#ffb14f","M25 46 15 28 36 24 43 32H57L64 24 85 28 75 46 79 59 60 79H40L21 59Z M30 44 44 51 34 54Z M70 44 56 51 66 54Z M41 60H59L50 69Z M50 35V45 M32 66 42 72 M68 66 58 72"],
    ["Ombre Maya","Tempio notturno","#245956","#9affd5","M14 73V63H23V53H32V43H40V33H60V43H68V53H77V63H86V73Z M36 73 46 44H54L64 73 M25 37 19 21 37 26 M75 37 81 21 63 26 M50 29V14"],
    ["Taoismo","Equilibrio","#264755","#efeccd","M50 18A32 32 0 1 1 49 18 M50 18A16 16 0 0 1 50 50A16 16 0 0 0 50 82A32 32 0 0 0 50 18 M46 34A4 4 0 1 0 54 34A4 4 0 1 0 46 34 M46 66A4 4 0 1 0 54 66A4 4 0 1 0 46 66"],
    ["Taoismo","Gru di giada","#236a68","#ffebba","M10 40 43 52 60 19 58 48 73 38 88 43 71 44 61 59 36 65 25 80 30 61Z M34 54 18 25 45 47 M47 64 69 78 M53 62 78 74"],
    ["Neutre","Custode","#414059","#f6dbac","M25 73 26 39 50 15 74 39 75 73 59 64 50 80 41 64Z M30 44 50 32 70 44 50 68Z M36 46 46 49 M64 46 54 49"]
  ];
  const key="holywar.profile.v1";
  let saved={avatar:0,badges:[]};
  try {
    const data=JSON.parse(localStorage.getItem(key));
    if(Number.isInteger(data?.avatar) && data.avatar>=0 && data.avatar<33 && Array.isArray(data.badges))
      saved={avatar:data.avatar,badges:[...new Set(data.version===2?data.badges:[])].filter(i=>Number.isInteger(i) && i>=0 && i<31).slice(0,3)};
  } catch {}
  const eloKey="holywar.rating.v1";
  let rating={elo:0,peak:0};
  try { Object.assign(rating,JSON.parse(localStorage.getItem(eloKey))); } catch {}
  function updateRating(result){
    if(!result) return;
    rating={elo:result.after,peak:Math.max(rating.peak,result.before,result.after)};
    localStorage.setItem(eloKey,JSON.stringify(rating));
  }
  // One engraved silhouette per division, in ladder order.
  const metals=[
    ["#733319","#ffa563"],["#344968","#e0eeff"],["#874509","#ffdf6e"],
    ["#16665e","#adffea"],["#173997","#72e7ff"],["#53208d","#f0abff"],["#963256","#fff4b1"]
  ];
  const seals=[
    "M50 20 73 43 65 67 50 80 35 67 27 43Z M30 44 50 33 70 44 50 65Z M42 48 47 51 M58 48 53 51 M50 23V32",
    "M27 58V42Q50 9 73 42V58L57 74V49L70 42 50 45 30 42 43 49V74Z M50 19V41 M50 54V79",
    "M31 46 20 39 15 23 37 37 50 27 63 37 85 23 80 39 69 46 64 66 50 79 36 66Z M35 48 46 53 36 55 M65 48 54 53 64 55 M50 33V43 M44 65H56",
    "M18 72 33 37 56 24 68 31 82 48 62 43 58 57 37 73 45 53Z M53 35H61L56 39Z M23 64 32 48",
    "M50 23 67 43 83 29 75 54 60 62 50 79 40 62 25 54 17 29 33 43Z M34 46 46 51 M66 46 54 51 M50 32V62 M21 43 32 51 M79 43 68 51",
    "M25 35 38 44 50 21 62 44 75 35 69 60 50 77 31 60Z M34 51H66 M42 59 50 69 58 59 M50 36V44",
    "M25 21 43 39H57L75 21 69 49 75 69 59 62 50 80 41 62 25 69 31 49Z M35 46 45 51 39 53Z M65 46 55 51 61 53Z M46 65H54",
    "M50 17 62 35 76 31 70 52 50 77 30 52 24 31 38 35Z M32 45Q50 29 68 45Q50 61 32 45Z M50 39V51 M50 56V66 M25 53V64 M75 53V64",
    "M50 16 56 33 74 26 67 44 84 50 67 56 74 74 56 67 50 84 44 67 26 74 33 56 16 50 33 44 26 26 44 33Z M50 34 64 50 50 66 36 50Z M50 43V57",
    "M63 21A30 30 0 1 0 80 57Q41 71 63 21Z M32 36 43 49 35 47 M67 32 70 39 77 42 70 45 67 52 64 45 57 42 64 39Z",
    "M50 21 64 41 83 31 78 46 63 54 76 52 68 63 57 65 50 80 43 65 32 63 24 52 37 54 22 46 17 31 36 41Z M50 34 58 47 50 62 42 47Z",
    "M50 32 60 49 83 28 78 49 64 58 74 57 63 69 54 65 50 82 46 65 37 69 26 57 36 58 22 49 17 28 40 49Z M33 26Q50 13 67 26Q50 35 33 26Z M50 45V58",
    "M17 49 37 35 30 22 56 33 77 24 68 42 81 53 58 51 50 62 72 59 54 75 27 70 38 52Z M42 41 54 45 45 48Z",
    "M50 17 72 34 78 57 50 82 22 57 28 34Z M28 34 42 39 50 17 58 39 72 34 M22 57 42 39 50 82 58 39 78 57 M36 54 43 57 M64 54 57 57",
    "M50 17 62 35 77 28 72 56 60 73 50 81 40 73 28 56 23 28 38 35Z M28 42 50 52 72 42 M34 50 45 55 36 57Z M66 50 55 55 64 57Z M50 28 56 38 50 45 44 38Z M50 58V73",
    "M50 20Q27 40 50 65Q73 40 50 20Z M50 65Q19 63 19 34Q37 35 50 65Q63 35 81 34Q81 63 50 65Z M22 58Q50 68 78 58Q50 88 22 58Z M50 34V49",
    "M50 15 62 36 83 29 69 52 75 67 56 62 50 83 44 62 25 67 31 52 17 29 38 36Z M28 47Q50 25 72 47Q50 69 28 47Z M50 37 56 47 50 57 44 47Z",
    "M50 14 57 34 75 25 66 43 86 50 66 57 75 75 57 66 50 86 43 66 25 75 34 57 14 50 34 43 25 25 43 34Z M24 50Q50 22 76 50Q50 78 24 50Z M50 36 59 50 50 64 41 50Z M50 45V55"
  ];
  function portrait(id){
    const index=id-art.length;
    const rank=ladder()[index];
    const [religion,name,bg,fg,path]=rank && seals[index] ?
      ["Rango",rank.name,...metals[index===17?6:Math.floor(index/3)],seals[index]] : art[id]||art[14];
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("viewBox","0 0 100 100");
    svg.setAttribute("aria-label",religion+" · "+name);
    svg.classList.add("portrait");
    svg.innerHTML='<circle cx="50" cy="50" r="49" fill="'+bg+'" stroke="'+fg+'" stroke-width="2"/>'+
      '<circle cx="50" cy="50" r="44" stroke="'+fg+'" fill="none" stroke-dasharray="1 3" stroke-width="2"/>'+
      '<circle cx="50" cy="50" r="39" fill="#06082188"/>'+
      '<path stroke="'+fg+'" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" fill="'+fg+'" fill-opacity=".29" fill-rule="evenodd" d="'+path+'"/>';
    if(rank){
      svg.classList.add("rank-portrait");
      svg.insertAdjacentHTML("beforeend", [0,90,180,270].map(angle=>
        '<path transform="rotate('+angle+' 50 50)" fill="'+fg+'" d="M50 2 54 7 50 13 46 7Z M30 10 43 7 39 10Z M70 10 57 7 61 10Z"/>'
      ).join(""));
    }
    return svg;
  }
  function badge(id){
    const node=document.createElement("span");
    node.className="profile-badge";
    node.style.setProperty("--hue",String(id*137%360));
      node.textContent=[..."✧♛⚔♜ϟ☀☾⚖✊✚❖✦✎⚒☘♞♚♟✿♡✵✪♠♣♥♦✶✹✴☄⚑"][id];
      node.title=milestones([])[id]?.name||"";
    node.setAttribute("aria-label",node.title);
    return node;
  }
  function show(node,profile){
    node.replaceChildren(portrait(profile.avatar));
    const row=document.createElement("span");
    row.className="badge-row";
    row.append(...profile.badges.filter(i=>i<31).map(badge));
    node.append(row);
  }
  function render(game){
    for(const [i,p] of game.players.entries()){
      const religion=art.findIndex(a=>a[0]===p.religion);
      const profile=game.mode==="online" ? {avatar:p.avatar??14,badges:p.badges||[]} :
        p.index===0?saved:{avatar:religion<0 || religion===14?14:religion+1,badges:[]};
      show($(i?".opponent-summary .avatar":".own-summary .avatar"),profile);
      if(game.winner===i) show($("#winner-avatar"),profile);
    }
  }
  const dialog=$("#profile-dialog");
  let draft;
  function refresh(){
    show($("#profile-preview"),draft);
    $("#profile-elo").textContent=rating.elo+" ELO · "+ladder()[rankAt(rating.elo)].name;
    $("#rank-distance").textContent=rankProgress(rating.elo);
    $("#badge-count").textContent=draft.badges.length+" / 3";
    $("#avatar-label").textContent=art[draft.avatar]?.slice(0,2).join(" · ") || ladder()[draft.avatar-art.length].name;
    $$("#rank-picker button").forEach((b,i)=>b.setAttribute("aria-pressed",String(i+art.length===draft.avatar)));
    $$("#avatar-picker button").forEach((b,i)=>b.setAttribute("aria-pressed",String(i===draft.avatar)));
    $$("#badge-picker button").forEach(b=>{
      const selected=draft.badges.includes(Number(b.value));
      b.setAttribute("aria-pressed",String(selected));
      b.disabled=b.dataset.locked==="true" || (!selected && draft.badges.length>=3);
    });
  }
  art.forEach(([religion,name],i)=>{
    const b=document.createElement("button");
    b.type="button";
    b.title=religion+" · "+name;
    b.append(portrait(i));
    b.onclick=()=>{draft.avatar=i;refresh();};
    $("#avatar-picker").append(b);
  });
  function selectTab(rank){
    $("#avatar-picker").hidden=rank;
    $("#rank-picker").hidden=!rank;
    $("#base-tab").setAttribute("aria-pressed",String(!rank));
    $("#rank-tab").setAttribute("aria-pressed",String(rank));
  }
  $("#base-tab").onclick=()=>selectTab(false);
  $("#rank-tab").onclick=()=>selectTab(true);
  $("#menu-profile").onclick=async()=>{
    try {
      const earned=(await matchArchive.medals()).filter(m=>m.earned);
      const items=earned;
      selectTab(saved.avatar>=art.length);
      $("#rank-picker").replaceChildren(...ladder().map((r,i)=>{
        const b=document.createElement("button"), id=art.length+i;
        b.type="button";
        b.disabled=rating.peak<r.floor;
        b.title=r.name+" · "+(b.disabled?"Richiede "+r.floor+" ELO":"Sbloccato");
        b.append(portrait(id),r.name);
        if(b.disabled) b.append(document.createElement("br"),r.floor+" ELO");
        b.onclick=()=>{draft.avatar=id;refresh();};
        return b;
      }));
      draft={version:2,avatar:saved.avatar,badges:saved.badges.filter(id=>items.some(m=>m.id===id && m.earned))};
      $("#profile-name").value=ui.options.username;
      $("#badge-picker").replaceChildren(...items.map(m=>{
        const b=document.createElement("button");
        b.type="button";
        b.value=m.id;
        b.dataset.locked=String(!m.earned);
        b.title=m.name+(m.earned?"":" · Richiede "+m.floor+" ELO");
        const symbol=badge(m.id);
        symbol.title=b.title;
        b.append(symbol);
        b.onclick=()=>{
          if(draft.badges.includes(m.id)) draft.badges=draft.badges.filter(i=>i!==m.id);
          else if(draft.badges.length<3) draft.badges.push(m.id);
          refresh();
        };
        return b;
      }));
      refresh();
      $("#main-menu-dialog").close();
      dialog.showModal();
    } catch {setMessage("Impossibile leggere il profilo locale.",true);}
  };
  $("#profile-form").onsubmit=async e=>{
    e.preventDefault();
    try{
      ui.options=await api("/api/options",{...ui.options,username:$("#profile-name").value});
      localStorage.setItem(key,JSON.stringify(draft));
      saved=draft;
      $("#player-name").value=ui.options.username;
      dialog.close();
    } catch(err){setMessage(err.message,true);}
  };
  dialog.onclose=openMainMenu;
  fetch("version.txt",{cache:"no-store"}).then(r=>r.ok?r.text():"").then(v=>{
    if(v) $("#game-version").textContent="v"+v.trim();
  }).catch(()=>{});
  return {render,badge,current:()=>({...saved,elo:rating.elo}),rating:()=>rating,updateRating,resetBadges(){
    rating={elo:0,peak:0};
    localStorage.removeItem(eloKey);
    saved.badges=[];
    if(saved.avatar>art.length) saved.avatar=0;
    localStorage.setItem(key,JSON.stringify(saved));
  }};
})();
