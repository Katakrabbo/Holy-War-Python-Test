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
    if(Number.isInteger(data?.avatar) && art[data.avatar] && Array.isArray(data.badges))
      saved={avatar:data.avatar,badges:[...new Set(data.version===2?data.badges:[])].filter(i=>Number.isInteger(i) && i>=0 && i<49).slice(0,3)};
  } catch {}
  const eloKey="holywar.rating.v1";
  let rating={elo:0,peak:0};
  try { Object.assign(rating,JSON.parse(localStorage.getItem(eloKey))); } catch {}
  function updateRating(result){
    if(!result) return;
    rating={elo:result.after,peak:Math.max(rating.peak,result.before,result.after)};
    localStorage.setItem(eloKey,JSON.stringify(rating));
  }
  function portrait(id){
    const [religion,name,bg,fg,path]=art[id]||art[14];
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("viewBox","0 0 100 100");
    svg.setAttribute("aria-label",religion+" · "+name);
    svg.classList.add("portrait");
    svg.innerHTML='<circle cx="50" cy="50" r="49" fill="'+bg+'" stroke="'+fg+'" stroke-width="2"/>'+
      '<circle cx="50" cy="50" r="44" stroke="'+fg+'" fill="none" stroke-dasharray="1 3" stroke-width="2"/>'+
      '<circle cx="50" cy="50" r="39" fill="#06082188"/>'+
      '<path stroke="'+fg+'" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" fill="'+fg+'" fill-opacity=".29" fill-rule="evenodd" d="'+path+'"/>';
    return svg;
  }
  function badge(id){
    const node=document.createElement("span");
    node.className="profile-badge";
    node.style.setProperty("--hue",String(id*137%360));
    if(id>=31){
      const rank=ladder()[id-31];
      node.classList.add("rank-badge");
      node.textContent=["♜","♞","♝","♛","♦","♚","✵"][Math.floor((id-31)/3)+(id===48?1:0)]+(rank?.name.split(" ")[1]||"");
      node.title=rank?.name||"";
    } else {
      node.textContent=[..."✧♛⚔♜ϟ☀☾⚖✊✚❖✦✎⚒☘♞♚♟✿♡✵✪♠♣♥♦✶✹✴☄⚑"][id];
      node.title=milestones([])[id]?.name||"";
    }
    node.setAttribute("aria-label",node.title);
    return node;
  }
  function show(node,profile){
    node.replaceChildren(portrait(profile.avatar));
    const row=document.createElement("span");
    row.className="badge-row";
    row.append(...profile.badges.map(badge));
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
    $("#avatar-label").textContent=art[draft.avatar].slice(0,2).join(" · ");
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
  $("#menu-profile").onclick=async()=>{
    try {
      const earned=(await matchArchive.medals()).filter(m=>m.earned);
      const icons=ladder().map((r,i)=>({...r,id:31+i,earned:rating.peak>=r.floor}));
      const items=earned.concat(icons);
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
    localStorage.setItem(key,JSON.stringify(saved));
  }};
})();
