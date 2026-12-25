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
      saved={avatar:data.avatar,badges:[...new Set(data.version===2?data.badges:[])].filter(i=>Number.isInteger(i) && i>=0 && i<60).slice(0,3)};
  } catch {}
  const eloKey="holywar.rating.v1";
  let rating={elo:0,peak:0};
  try { Object.assign(rating,JSON.parse(localStorage.getItem(eloKey))); } catch {}
  function updateRating(result){
    if(!result) return;
    const peak=Math.max(rating.peak,result.before,result.after);
    const reached=rankAt(peak)>rankAt(rating.peak) || (!rating.reached && !rankAt(peak))?Date.now():rating.reached;
    const currentReached=rankAt(result.before)!==rankAt(result.after) || (!rating.currentReached && !rankAt(result.after))
      ? Date.now() : rating.currentReached;
    rating={elo:result.after,peak,reached,currentReached};
    localStorage.setItem(eloKey,JSON.stringify(rating));
  }
  // Each division has its own palette, engraving and inset jewel.
  const insignia=[
    ["Braciere","#671e1b","#ff9866","M24 50H76L64 63H36Z M46 63V71L32 78H68L54 71V63 M40 44Q31 34 47 17Q45 30 55 31L59 24Q70 38 59 44Z"],
    ["Incudine","#663526","#ffbf79","M18 37H79L72 48H60L56 60L67 72H32L43 60L39 49Q25 48 18 37Z M36 32V26H67V32 M50 16V22 M27 21L31 26 M73 21L69 26"],
    ["Forgia celeste","#80293b","#ffda91","M31 70L66 25 77 19 75 32 37 75Z M69 70L34 25 23 19 25 32 63 75Z M24 56L45 73 M76 56L55 73 M49 34L42 22 50 14 58 22Z"],
    ["Faro","#283156","#afcaff","M33 73L42 41H58L67 73Z M36 41H64L60 27H40Z M34 27L50 16 66 27Z M27 78Q39 72 50 78T73 78 M31 33L16 28 M69 33L84 28 M50 53V61"],
    ["Sestante","#20445d","#8deeff","M27 29L69 72 M73 29L31 72 M20 58Q50 91 80 58L50 21Z M29 57Q50 75 71 57 M46 24A5 5 0 1 1 54 24 M50 59V69"],
    ["Astrolabio","#534568","#f4e3ff","M22 50A28 28 0 1 0 78 50A28 28 0 1 0 22 50 M50 22Q20 50 50 78Q80 50 50 22 M22 50Q50 32 78 50Q50 68 22 50 M24 76L76 24 M17 35L25 32 M75 68L83 65"],
    ["Chiave del sole","#845010","#ffdc51","M35 41A13 13 0 1 1 48 54L30 73 20 64 26 58 32 62 37 56 32 52 41 45Z M49 34L56 27 63 34 56 41Z M56 14V19 M72 21L77 17 M73 34H83 M68 48L75 55"],
    ["Arpa votiva","#873d19","#ffbc36","M25 25Q32 17 42 27Q52 36 73 22Q57 44 66 67L71 74H33L39 65Q13 49 25 25Z M34 32V50L40 58V35 M48 39V61 M56 37V61 M37 66H64"],
    ["Scarabeo reale","#734023","#fff19c","M36 40Q50 23 64 40L68 55Q65 71 50 78Q35 71 32 55Z M34 46H66 M50 46V77 M31 43L20 36 26 26 M69 43L80 36 74 26 M29 52H17 M71 52H83 M30 61L22 69 M70 61L78 69 M42 23A8 8 0 1 0 58 23A8 8 0 1 0 42 23"],
    ["Nautilo","#13506a","#65ffdf","M78 52Q76 18 44 22C13 26 15 73 46 77C80 80 83 42 58 36C32 31 30 63 49 62Q64 61 54 48L48 51 M34 27L41 40 M21 47L36 48 M29 66L41 58 M51 76L50 63 M72 66L61 59"],
    ["Medusa astrale","#235866","#b2ffc3","M20 48Q24 19 50 19Q76 19 80 48Q65 56 50 48Q35 56 20 48Z M36 48Q32 32 50 19Q68 32 64 48 M31 56Q24 61 35 71 M44 54Q36 67 47 81 M56 54Q64 67 53 81 M69 56Q76 61 65 71"],
    ["Veliero delle nebbie","#155779","#ccfffa","M19 58H81L68 71H32Z M49 57V16L25 51H49 M56 24L75 50H56Z M27 78Q39 72 50 78T73 78 M49 16H63L57 21"],
    ["Prisma","#16388b","#66cfff","M50 20 78 69H22Z M50 39 61 60H39Z M14 41L36 48 65 46 83 35 M65 51L85 47 M67 55L84 60 M40 76H60"],
    ["Colibrì di ghiaccio","#353693","#90f3ff","M17 19L49 40 68 34 85 43 66 44 55 58 32 77 40 56 25 47 46 48Z M23 29L48 48 M50 35L65 16 62 32 M56 61L51 78 43 70"],
    ["Cattedrale di cristallo","#392078","#c1cdff","M25 69V41L37 29V53L50 15 63 53V29L75 41V69L50 80Z M37 53L50 80 63 53 M25 41L37 53 25 69 M75 41L63 53 75 69 M50 15V70 M32 22L37 17 M68 22L63 17"],
    ["Clessidra eterna","#531771","#eb90ff","M28 22H72V29H28Z M28 71H72V78H28Z M34 29Q33 41 50 50Q67 41 66 29 M34 71Q33 59 50 50Q67 59 66 71 M40 37H60L50 45Z M39 70L50 62 61 70 M21 43V57 M79 43V57"],
    ["Portale dei mondi","#672353","#ffb5eb","M25 70V45A25 25 0 0 1 75 45V70H64V45A14 14 0 0 0 36 45V70Z M23 71H77 M31 77H69 M50 21V31 M30 30L39 38 M70 30L61 38 M50 41L57 51 50 62 43 51Z M17 48H25 M75 48H83"],
    ["Oracolo dell’eclissi","#562367","#ffecac","M25 50A25 25 0 1 0 75 50A25 25 0 1 0 25 50 M33 47Q47 11 67 47Q48 32 33 47Z M50 42L61 54 50 74 39 54Z M50 12V32 M23 23L35 35 M77 23L65 35 M13 50H31 M69 50H87 M21 73L34 63 M79 73L66 63 M50 74V88"]
  ];
  function portrait(id){
    const index=id-art.length;
    const rank=ladder()[index];
    const [religion,name,bg,fg,path]=rank && insignia[index] ?
      [rank.name,...insignia[index]] : art[id]||art[14];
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
      svg.querySelector("path").setAttribute("stroke-width","2.5");
      svg.insertAdjacentHTML("beforeend",Array.from({length:8+index*2},(_,n)=>
        '<path transform="rotate('+(360*n/(8+index*2))+' 50 50)" stroke="'+fg+'" stroke-width="1.6" d="M50 4V9"/>'
      ).join(""));
      svg.insertAdjacentHTML("beforeend", [0,90,180,270].map(angle=>
        '<path transform="rotate('+angle+' 50 50)" fill="'+fg+'" d="M50 2 54 7 50 13 46 7Z M30 10 43 7 39 10Z M70 10 57 7 61 10Z"/>'
      ).join(""));
    }
    return svg;
  }
  function badge(id,record){
    const node=document.createElement("span");
    node.className="profile-badge";
    const medal=milestones([])[id];
    if(!medal) return node;
    const rank=badgeTier(medal,record);
    node.dataset.tier=String(rank);
    node.innerHTML=medalArt(id,rank,medal.tiers.length===1);
    const grade=rank ? (medal.tiers.length===1?"Ottenuta":medalGrades[rank]) : "Da sbloccare";
    node.dataset.tip=medal.name+" · "+medalDescription(medal,rank)+" · "+grade;
    node.setAttribute("aria-label",node.dataset.tip);
    return node;
  }
  function show(node,profile){
    node.replaceChildren(portrait(profile.avatar??0));
    const row=document.createElement("span");
    row.className="badge-row";
    row.append(...(profile.badges||[]).slice(0,3).filter(i=>Number.isInteger(i) && i>=0 && i<milestones([]).length).map(id=>badge(id,(profile.medalRecords??profile.badgeRecords)?.[id])));
    node.append(row);
  }
  const day=stamp=>new Date(stamp).toLocaleDateString("it-IT");
  let personalRecords={};
  function collectionFrom(games){
    const online=games.filter(g=>g.mode==="online" && g.rating).sort((a,b)=>b.id-a.id);
    const earned=milestones(games).filter(m=>m.rank>0);
    personalRecords=Object.fromEntries(earned.map(m=>[m.id,m.record]));
    return {
      medals:earned.map(m=>m.id),
      medalRecords:personalRecords,
      history:online.map(g=>[g.endedAt??g.id+g.duration,g.rating.before,g.rating.after])
    };
  }
  async function collection(){
    return collectionFrom(await matchArchive.stats());
  }
  async function onlineCollection(){
    try { return await collection(); }
    catch { return {medals:saved.badges,history:[]}; }
  }
  async function restorePeakDate(){
    try {
      const {history}=await collection();
      if(rating.reached && rating.currentReached) return;
      const entered=([,before,after])=>rankAt(before)!==rankAt(after);
      const initial=history.at(-1)?.[0];
      const best=history.findLast(row=>entered(row) && rankAt(row[2])===rankAt(rating.peak));
      const current=history.find(row=>entered(row) && rankAt(row[2])===rankAt(rating.elo));
      rating.reached ||= best?.[0] || (!rankAt(rating.peak) && initial);
      rating.currentReached ||= current?.[0] || (!rankAt(rating.elo) && initial);
      localStorage.setItem(eloKey,JSON.stringify(rating));
    } catch { /* Old profiles may not have a dated history. */ }
  }
  function rankToken(profile,best,expanded=false){
    const elo=best?Math.max(profile.elo||0,profile.peak||0):profile.elo||0;
    const index=rankAt(elo), name=ladder()[index].name;
    const heading=best?"Record":"Attuale";
    const date=best?profile.reached:profile.currentReached;
    const stamp=date?day(date):index?"Data non disponibile":"Rango iniziale";
    const item=document.createElement("span");
    item.className="rank-token"+(best?" peak-token":"");
    item.dataset.tip=heading+" · "+name+"\n"+elo+" ELO"+(profile.compact?"":"\n"+stamp);
    item.setAttribute("aria-label",item.dataset.tip);
    item.append(portrait(art.length+index));
    if(expanded){
      const text=document.createElement("span");
      const title=document.createElement("small"), rank=document.createElement("b");
      title.textContent=heading;
      rank.textContent=name;
      text.append(title,rank,elo+" ELO");
      if(best) text.append(document.createElement("br"),stamp);
      item.append(text);
    }
    return item;
  }
  function ranks(profile){
    const pair=document.createElement("span");
    pair.className="rank-pair";
    pair.append(rankToken(profile,false),rankToken(profile,true));
    return pair;
  }
  function seatProfile(node,person){
    const key=JSON.stringify(person||null);
    if(node.dataset.profile===key) return;
    node.dataset.profile=key;
    node.replaceChildren();
    if(!person){node.textContent="Libero";return;}
    const face=document.createElement("span"), name=document.createElement("span");
    face.className="seat-face";
    show(face,person);
    name.textContent=person.name;
    node.append(face,name,ranks(person));
  }
  function banner(parent,profile){
    const peak=Math.max(profile.elo,profile.peak||0);
    const index=rankAt(peak), name=ladder()[index].name;
    const reached=profile.reached?"Raggiunto il "+day(profile.reached):index?"Data non disponibile":"Rango iniziale";
    parent.className="best-banner";
    parent.dataset.tip=["Rango massimo · "+name,reached,"Record · "+peak+" ELO"].join("\n");
    parent.setAttribute("aria-label",parent.dataset.tip);
    const text=document.createElement("span"), rank=document.createElement("strong");
    text.textContent="Rango massimo";
    rank.textContent=name;
    text.append(rank);
    parent.replaceChildren(portrait(art.length+index),text);
  }
  const details=$("#player-details");
  let inspection=0;
  details.addEventListener("close",()=>inspection++);
  function drawHistory(rows,more,load){
    const chart=$("#elo-plot"), list=$("#elo-games");
    const newer=$("#history-newer"), older=$("#history-older");
    $(".history-paging").hidden=!rows.length;
    if(!rows.length){
      chart.textContent="Nessun duello classificato.";
      list.replaceChildren();
      return;
    }
    function page(offset){
      const slice=rows.slice(offset,offset+5);
      list.replaceChildren();
      for(const [stamp,before,after] of slice){
        const row=document.createElement("div"), delta=document.createElement("b");
        delta.textContent=signed(after-before);
        delta.className=after>=before?"gain":"loss";
        const score=document.createElement("span");
        score.textContent=before+" → "+after;
        row.append(day(stamp),score,delta);
        if(rankAt(before)!==rankAt(after)){
          const change=document.createElement("small");
          change.textContent=ladder()[rankAt(before)].name+" → "+ladder()[rankAt(after)].name;
          row.append(change);
        }
        row.dataset.tip=ladder()[rankAt(after)].name+" · "+after+" ELO";
        list.append(row);
      }
      const series=[slice.at(-1)[1],...slice.map(r=>r[2]).reverse()];
      const low=Math.min(...series), spread=Math.max(1,Math.max(...series)-low);
      const points=series.map((n,i)=>[6+i*348/(series.length-1),70-(n-low)*61/spread]);
      chart.innerHTML='<svg viewBox="0 0 360 78" aria-hidden="true"><polyline fill="none" stroke="currentColor" stroke-width="2" points="'+points.join(" ")+'"/>'+
        points.map(([x,y])=>'<circle fill="currentColor" cx="'+x+'" cy="'+y+'" r="3"/>').join("")+'</svg>';
      chart.dataset.tip="Dal duello più vecchio al più recente della pagina";
      newer.disabled=!offset;
      older.disabled=offset+5>=rows.length && !more;
      $("#history-page").textContent=(offset+1)+" – "+(offset+slice.length);
      newer.onclick=()=>page(offset-5);
      older.onclick=async()=>{
        if(offset+5>=rows.length && more){
          older.disabled=true;
          const result=await load(rows.length);
          if(!result) return;
          rows.push(...result.history);
          more=result.more;
        }
        if(offset+5<rows.length) page(offset+5);
      };
    }
    page(0);
  }
  async function inspect(name,profile,seat){
    const ticket=++inspection;
    $("#inspected-name").textContent=name;
    show($("#inspected-avatar"),profile);
    const status=$("#inspect-status");
    status.textContent="Caricamento profilo…";
    $(".collection-body").hidden=true;
    $("#inspected-current").textContent="";
    $("#inspected-best").replaceChildren();
    $("#inspected-best").hidden=true;
    delete $("#inspected-current").dataset.tip;
    details.showModal();
    async function load(offset){
      try{
        const data=seat==null ? {...profile,...rating,...await collection()} :
          await api("/api/multiplayer/profile",{seat,offset});
        if(ticket!==inspection) return;
        if(!data.ok && seat!=null) throw new Error();
        return data;
      }catch{
        if(ticket===inspection) status.textContent="Profilo non disponibile. Riprova tra poco.";
      }
    }
    const data=await load(0);
    if(!data) return;
    status.textContent="";
    $(".collection-body").hidden=false;
    $("#inspected-best").hidden=false;
    show($("#inspected-avatar"),data);
    $("#inspected-best").replaceChildren(rankToken(data,true,true));
    $("#inspected-current").replaceChildren(rankToken(data,false,true));
    $("#collection-total").textContent=data.medals.length;
    const medals=$("#collection-medals");
    medals.replaceChildren();
    if(!data.medals.length) medals.textContent="Nessuna medaglia ottenuta.";
    for(const id of data.medals){
      const row=document.createElement("div"), icon=badge(id,data.medalRecords?.[id]);
      row.dataset.tip=icon.dataset.tip;
      const medal=milestones([])[id];
      row.append(icon,medal ? medalName({...medal,rank:badgeTier(medal,data.medalRecords?.[id])}) : "");
      medals.append(row);
    }
    drawHistory(data.history,data.more,load);
  }
  function bindProfile(node,open){
    node.oncontextmenu=open?event=>{event.preventDefault();open();}:null;
    if(open) node.dataset.tip="Tasto destro · Medaglie e storico ELO";
    else delete node.dataset.tip;
  }
  function render(game){
    for(const [i,p] of game.players.entries()){
      const religion=art.findIndex(a=>a[0]===p.religion);
      const profile=game.mode==="online" ? {avatar:p.avatar??14,badges:p.badges||[],medalRecords:p.badgeRecords} :
        p.index===0?{...saved,medalRecords:personalRecords}:{avatar:religion<0 || religion===14?14:religion+1,badges:[]};
      const panel=$(i?".opponent-summary":".own-summary");
      show(panel.querySelector(".avatar"),profile);
      const local=game.mode==="online" ? !game.spectator && p.index===game.viewer_index : p.index===0;
      const stats=local?rating:game.mode==="online" && p.elo!=null?p:null;
      const open=stats?()=>inspect(p.name,profile,local?null:p.index):null;
      bindProfile(panel,open);
      const identity=panel.querySelector(".identity-row");
      identity.querySelector("small").hidden=!!stats;
      panel.querySelector(".rank-pair")?.remove();
      if(stats) identity.after(ranks(stats));
      if(game.winner===i){
        show($("#winner-avatar"),profile);
        bindProfile($("#winner-avatar"),open);
      }
    }
  }
  const dialog=$("#profile-dialog");
  let draft;
  const mine=()=>inspect(ui.options.username,draft);
  $("#my-collection").onclick=mine;
  bindProfile($("#profile-preview"),mine);
  for(const id of ["profile-best","profile-elo","rank-distance"]){
    $("#"+id).oncontextmenu=event=>{event.preventDefault();mine();};
  }
  function refresh(){
    show($("#profile-preview"),{...draft,medalRecords:personalRecords});
    banner($("#profile-best"),rating);
    $("#profile-elo").dataset.tip=rankProgress(rating.elo);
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
    b.dataset.tip=religion+" · "+name;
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
      const earned=(await matchArchive.medals()).filter(m=>m.rank>0);
      personalRecords=Object.fromEntries(earned.map(m=>[m.id,m.record]));
      const items=earned;
      selectTab(saved.avatar>=art.length);
      $("#rank-picker").replaceChildren(...ladder().map((r,i)=>{
        const b=document.createElement("button"), id=art.length+i;
        b.type="button";
        b.disabled=rating.peak<r.floor;
        b.dataset.tip=insignia[i][0]+" · "+r.name+" · "+(b.disabled?"Richiede "+r.floor+" ELO":"Sbloccato");
        b.append(portrait(id),r.name);
        if(b.disabled) b.append(document.createElement("br"),r.floor+" ELO");
        b.onclick=()=>{draft.avatar=id;refresh();};
        return b;
      }));
      draft={version:2,avatar:saved.avatar,badges:saved.badges.filter(id=>items.some(m=>m.id===id && m.rank>0))};
      $("#profile-name").value=ui.options.username;
      $("#badge-picker").replaceChildren(...items.map(m=>{
        const b=document.createElement("button");
        b.type="button";
        b.value=m.id;
        b.dataset.locked=String(!m.rank);
        const symbol=badge(m.id,m.record);
        b.dataset.tip=symbol.dataset.tip;
        b.setAttribute("aria-label",symbol.dataset.tip);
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
      $("#badge-picker").scrollTop=0;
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
  $("#changelog-link").onclick=async()=>{
    const popup=$("#changelog-dialog");
    $("#changelog-title").textContent="Changelog "+$("#game-version").textContent;
    const body=$("#changelog-body");
    body.textContent=ui.config?.release_notes || "Caricamento...";
    popup.showModal();
    body.scrollTop=0;
    if(!ui.config?.release_notes){
      const notes=await fetch("changelog.txt",{cache:"no-store"}).then(r=>r.ok?r.text():"").catch(()=>"");
      body.textContent=notes.trim() || "Nessuna nota disponibile per questa versione.";
    }
  };
  fetch("version.txt",{cache:"no-store"}).then(r=>r.ok?r.text():"").then(v=>{
    if(v) $("#game-version").textContent="v"+v.trim();
  }).catch(()=>{});
  return {render,badge,ranks,seatProfile,rankPortrait:i=>portrait(art.length+i),onlineCollection,collectionFrom,restorePeakDate,current:()=>({...saved,...rating,badgeRecords:personalRecords}),rating:()=>rating,updateRating,resetBadges(){
    rating={elo:0,peak:0};
    localStorage.removeItem(eloKey);
    personalRecords={};
    saved.badges=[];
    if(saved.avatar>art.length) saved.avatar=0;
    localStorage.setItem(key,JSON.stringify(saved));
  }};
})();
