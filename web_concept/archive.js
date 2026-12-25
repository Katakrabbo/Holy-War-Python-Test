// Save only the view already shown to the player. Never request hidden hands.
const matchArchive = (() => {
  const panel = $("#archive");
  let recording, timer, database;
  function openDatabase() {
    if (!database) database = new Promise((resolve, reject) => {
      const request = indexedDB.open("holywar-matches", 2);
      request.onupgradeneeded = () => {
        for (const store of ["games","stats"]) {
          if (!request.result.objectStoreNames.contains(store)) request.result.createObjectStore(store,{keyPath:"id"});
        }
      };
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
    return database;
  }
  async function access(method, store = "games", value) {
    const db = await openDatabase();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(store, method === "getAll" ? "readonly" : "readwrite");
      const request = tx.objectStore(store)[method](...(value ? [value] : []));
      tx.oncomplete = () => resolve(request.result);
      tx.onabort = () => reject(tx.error);
    });
  }
  function start() {
    recording = {id: Date.now(), frames: [], peaks: {}};
  }
  function record(game) {
    if (!recording || game.spectator || !["ai","local","online"].includes(game.mode)) return;
    const seat = game.mode === "local" ? 0 : game.viewer_index;
    const player = game.players.find(p => p.index === seat);
    if (!player) return;
    for (const card of [...player.attack,...player.defense]) {
      if (!card || card.hidden) continue;
      recording.gear = Math.max(recording.gear || 0,card.equipment?.length || 0);
      for (const stat of ["strength","faith"]) {
        if (card[stat] != null && card[stat] > (recording.peaks[stat]?.value ?? -Infinity))
          recording.peaks[stat] = {name:card.name,value:card[stat]};
      }
    }
    const playerView = p => ({
      name:p.name, sin:p.sin, inspiration:p.inspiration, deck:p.deck_count, hand:p.hand_count,
      hidden:p.field_hidden,
      lines:[p.attack,p.defense,[...p.artifacts,p.building]].map(line =>
        line.map(c => !c || c.hidden ? "—" : c.name + (c.faith == null ? "" : " · " + c.faith)))
    });
    const frame = {
      turn:game.turn, phase:game.preparation ? "Preparazione" : ({main:"Fase principale",draw:"Pescata",active:"Azione"})[game.phase] || game.phase, active:game.players[game.active_player].name,
      players:game.players.map(playerView), event:game.logs.at(-1) || "Preparazione",
      winner:game.winner == null ? null : game.players[game.winner].name
    };
    if (JSON.stringify(frame) === JSON.stringify(recording.frames.at(-1))) return;
    recording.frames.push(frame);
    if (game.winner == null) return;
    recording.mode = game.mode;
    if(game.mode==="local"){
      access("put","games",recording).catch(()=>setMessage("Replay non salvato.",true));
      recording=null;
      return;
    }
    if(game.mode==="online" && player.rating) {
      recording.rating=player.rating;
      profiles.updateRating(player.rating);
    }
    const selected=game.mode==="online" ? ui.onlineDeck : game.own_deck;
    const stats = {
      deck:game.own_deck && {name:selected?.name || game.own_deck.name, id:selected?.id, cards:game.own_deck.cards},
      endedAt:Date.now(), turns:game.turn, rating:recording.rating, ...game.records?.[seat],
      id:recording.id, mode:game.mode, duration:Math.max(0,Date.now()-recording.id),
      won:game.players[game.winner]?.index === seat, opponent:game.players.find(p=>p.index!==seat).name,
      peaks:recording.peaks, gear:recording.gear || 0, religion:player.religion, finalSin:player.sin,
      resigned:game.surrendered != null, ...game.totals?.[seat]
    };
    Promise.all([access("put","games",recording),access("put","stats",stats)])
      .then(async () => {
        const games = (await access("getAll","stats")).reverse();
        const summary=profiles.collectionFrom(games);
        if(stats.rating && ui.lobbyId) {
          api("/api/multiplayer/profile-update",{...profiles.current(),...summary,lobby_id:ui.lobbyId}).catch(()=>{});
        }
        const previous = milestones(games.filter(g=>g.id!==stats.id));
        const unlocked = milestones(games).filter((m,i)=>m.rank > previous[i].rank);
        if (unlocked.length && ui.state?.match_id === game.match_id) {
          $("#outcome-medals").dataset.match = game.match_id;
          $("#outcome-medals").textContent = "✦ " + unlocked.map(medalName).join("  ·  ");
        }
      })
      .catch(() => setMessage("Salvataggio locale incompleto.",true));
    recording = null;
  }
  function node(tag, label, parent, style = "") {
    const element = document.createElement(tag);
    element.className = style;
    element.textContent = label;
    parent.append(element);
    return element;
  }
  function show(match) {
    clearInterval(timer);
    const pane = $("#replay");
    pane.replaceChildren();
    const controls = node("div","",pane);
    const slider = node("input","",controls);
    slider.type = "range";
    slider.setAttribute("aria-label","Fotogramma del replay");
    slider.min = 0;
    slider.max = match.frames.length - 1;
    slider.value = 0;
    const prev = node("button","Indietro",controls,"button button-quiet");
    const play = node("button","Riproduci",controls,"button button-primary");
    const next = node("button","Avanti",controls,"button button-quiet");
    const scene = node("div","",pane);
    function stop() { clearInterval(timer); timer = null; play.textContent = "Riproduci"; }
    function draw(index) {
      slider.value = index;
      const frame = match.frames[index];
      scene.replaceChildren();
      prev.disabled = index === 0;
      next.disabled = index === match.frames.length-1;
      if (next.disabled) stop();
      node("p",`${index+1} / ${match.frames.length} · Turno ${frame.turn} · ${frame.active} · ${frame.phase}`,scene);
      for (const p of [...frame.players].reverse()) {
        const side = node("section","",scene,"replay-side");
        node("strong",`${p.name} · Peccato ${p.sin} · Ispirazione ${p.inspiration} · Mano ${p.hand} · Mazzo ${p.deck}`,side);
        if (p.hidden) node("div","Schieramento coperto",side);
        else p.lines.forEach((line,i) => {
          const row = node("div","",side,"replay-row");
          node("b",["Attacco","Difesa","Supporti"][i],row);
          line.forEach(card => node("span",card,row));
        });
      }
      node("p",frame.event,scene);
      if (frame.winner) node("h3","Vince " + frame.winner,scene);
    }
    prev.onclick = () => draw(+slider.value-1);
    next.onclick = () => draw(+slider.value+1);
    slider.oninput = () => draw(+slider.value);
    play.onclick = () => {
      if (timer) return stop();
      if (next.disabled) draw(0);
      if (next.disabled) return;
      play.textContent = "Pausa";
      timer = setInterval(() => draw(+slider.value+1),1400);
    };
    stop();
    draw(0);
  }
  async function list() {
    const matches = $("#matches"), pane = $("#replay");
    matches.replaceChildren();
    pane.replaceChildren();
    try {
      const games = (await access("getAll")).reverse();
      node("small",games.length + (games.length === 1 ? " PARTITA CONCLUSA" : " PARTITE CONCLUSE"),matches,"eyebrow");
      if (!games.length) node("p","Qui troverai le partite concluse su questo dispositivo e browser. Il replay ricostruisce il campo visibile, senza mostrare il contenuto delle mani.",pane);
      for (const game of games) {
        const last = game.frames.at(-1);
        const item = node("button",new Date(game.id).toLocaleString("it") + " · " + game.mode.toUpperCase() +
          " · " + last.players.map(p=>p.name).join(" / ") + " · Vince " + last.winner + (game.rating?" · "+signed(game.rating.delta)+" ELO":""),matches,"button button-quiet");
        item.onclick = () => show(game);
      }
      if (games.length) {
        show(games[0]);
        node("button","Azzera storico e replay",matches,"button button-danger").onclick = async () => {
          if (!confirm("Eliminare tutte le partite e i replay da questo browser?")) return;
          clearInterval(timer);
          try { await access("clear"); await list(); }
          catch { pane.textContent = "Impossibile azzerare lo storico."; }
        };
      }
    } catch { pane.textContent = "Archivio non disponibile. Controlla le autorizzazioni per i dati locali."; }
  }
  $("#menu-achievements").onclick = async () => {
    $("#main-menu-dialog").close();
    $("#achievements").showModal();
    try { displayMilestones((await access("getAll","stats")).reverse()); }
    catch { $("#medals").textContent = "Achievement locali non disponibili."; }
  };
  $("#achievements").onclose = openMainMenu;

  function recordCard(parent,card,label,value) {
    const item = node("button","",parent,"record-item");
    const theme = cardTheme(card.card_type);
    const seal = node("span","",item,"record-seal "+theme);
    seal.innerHTML = crestFor(theme);
    const text = node("span","",item);
    node("small",label,text);
    node("strong",card.name,text);
    node("b",value,item);
    item.onclick = () => {
      const dialog = $("#record-card");
      renderPreview(dialog.querySelector(".card-preview"),{...card,type:card.card_type,cost:card.faith});
      dialog.querySelector("p").textContent = card.effect_text;
      dialog.showModal();
    };
  }
  function showRating(pane,games){
    const rating=profiles.rating(), ranks=ladder();
    const index=rankAt(rating.elo), current=ranks[index], next=ranks[index+1];
    const online=games.filter(g=>g.mode==="online").sort((a,b)=>a.id-b.id);
    const date=g=>new Date(g.endedAt??g.id+g.duration).toLocaleDateString("it-IT");
    const first=floor=>online.find(g=>g.rating && g.rating.before<floor && g.rating.after>=floor);
    const section=node("section","",pane,"rating-panel");
    const overview=node("div","",section,"rank-overview");
    overview.append(profiles.rankPortrait(index));
    const level=node("div","",overview);
    node("strong",current.name+" · "+rating.elo+" ELO",level);
    const bar=node("progress","",level);
    bar.max=next?next.floor-current.floor:1;
    bar.value=next?rating.elo-current.floor:1;
    node("small",rankProgress(rating.elo),level);
    const best=ranks[rankAt(rating.peak)], entry=first(best.floor), personal=first(rating.peak);
    const peak=node("div","",section,"rating-best");
    node("small","Rango massimo"+(entry?" · "+date(entry):""),peak);
    node("strong",best.name+" · "+rating.peak+" ELO",peak);
    node("small",personal?"Record ELO · "+date(personal):rating.peak?"Data non disponibile":"Rango iniziale",peak);
    const changes=node("div","",section,"rating-changes");
    for(const sign of [1,-1]){
      const g=online.filter(g=>g.rating?.delta*sign>0).sort((a,b)=>sign*(b.rating.delta-a.rating.delta))[0];
      const line=node("div",sign>0?"Guadagno massimo ":"Perdita massima ",changes);
      node("b",g?signed(g.rating.delta)+" ELO":"—",line,sign>0?"win":"loss");
      if(g) line.dataset.tip=g.opponent+" · "+date(g);
    }
    const open=node("button","Ranks",section,"button button-primary");
    open.onclick=()=>{
      const route=$("#rank-route");
      route.replaceChildren();
      $("#rank-road .dialog-heading p").textContent=current.name+" · "+rating.elo+" ELO · "+rankProgress(rating.elo);
      const ascent=milestones(online)[29];
      ranks.forEach((r,i)=>{
        const reached=rating.peak>=r.floor, match=first(r.floor);
        const row=Math.floor(i/6), col=row%2?6-i%6:i%6+1;
        const stop=node("section","",route,reached?"reached":"locked");
        stop.style.gridArea=(row+1)+" / "+col;
        stop.dataset.direction=i===17?"":i%6===5?"↓":row%2?"←":"→";
        if(i===index) stop.setAttribute("aria-current","step");
        node("small",(i===index?"Attuale · ":"")+r.floor+" ELO",stop);
        stop.append(profiles.rankPortrait(i));
        node("strong",r.name,stop);
        const tier=[0,6,12,17].indexOf(i);
        if(tier>=0) node("small",(ascent.rank>tier?"✓ ":"☆ ")+"Ascesa · "+["Bronzo","Argento","Oro","Platino"][tier],stop,"rank-award");
        node("small",i===0?"Inizio · 0 duelli":match?date(match)+" · "+(online.indexOf(match)+1)+" duelli":
          reached?"Data non disponibile":"Da sbloccare",stop,"rank-date");
      });
      $("#rank-road").showModal();
    };
  }
  function favorites(games,decks){
    const groups=new Map();
    for(const g of games){
      const name=decks ? g.deck?.name : g.religion;
      if(!name) continue;
      const key=decks ? g.deck.id || JSON.stringify([name,g.religion,g.deck.cards]) : name;
      if(!groups.has(key)) groups.set(key,{name,played:0,wins:0,cards:decks ? g.deck.cards : null});
      const row=groups.get(key);
      row.played++;
      if(g.won) row.wins++;
    }
    return [...groups.values()].sort((a,b)=>b.played-a.played || b.wins-a.wins ||
      a.name.localeCompare(b.name,"it")).slice(0,5);
  }
  function showFavorites(parent,games,decks){
    const panel=node("section","",parent);
    node("h3",decks?"Mazzi più usati":"Religioni preferite",panel);
    const table=node("table","",panel);
    const header=node("tr","",node("thead","",table));
    for(const label of ["Top 5","Giocate","Vinte","Perse"]) node("th",label,header);
    const body=node("tbody","",table);
    const rows=favorites(games,decks);
    for(const [index,entry] of rows.entries()){
      const row=node("tr","",body);
      const cell=node("th","",row);
      const title=(index+1)+". "+entry.name;
      if(decks && entry.cards?.length){
        const trigger=node("button",title,cell,"deck-name");
        const list=node("div","",cell,"deck-breakdown");
        node("strong","Ultima composizione giocata",list);
        const cards=node("div","",list);
        for(const [name,count] of entry.cards) node("span",count+" × "+name,cards);
        const place=()=>{
          const rect=trigger.getBoundingClientRect();
          const above=rect.top>innerHeight/2;
          list.style.left=Math.max(8,Math.min(innerWidth-list.offsetWidth-8,rect.left))+"px";
          list.style.maxHeight=Math.max(100,(above?rect.top:innerHeight-rect.bottom)-10)+"px";
          list.style.top=(above ? rect.top-list.offsetHeight : rect.bottom)+"px";
        };
        trigger.onpointerenter=trigger.onfocus=place;
        trigger.onclick=()=>{trigger.focus();place();};
        trigger.onkeydown=e=>{if(e.key==="Escape"){e.preventDefault();trigger.blur();}};
      }else cell.textContent=title;
      for(const value of [entry.played,entry.wins,entry.played-entry.wins]) node("td",value,row);
    }
    if(!rows.length) node("p","Nessuna partita registrata.",panel);
    if(decks && games.some(g=>!g.deck)) node("small","Le partite senza dati sul mazzo sono escluse.",panel);
  }
  async function statistics(mode="all") {
    const pane = $("#records");
    pane.replaceChildren();
    try {
      const all=(await access("getAll","stats")).reverse().filter(g=>["ai","online"].includes(g.mode));
      const games=all.filter(g=>mode==="all" || g.mode===mode);
      const tabs=node("div","",pane,"record-tabs");
      for(const [key,label] of [["all","Generale"],["ai","Contro IA"],["online","Online"]]){
        const b=node("button",label,tabs,"button");
        b.setAttribute("aria-pressed",String(key===mode));
        b.onclick=()=>statistics(key);
      }
      if(mode!=="ai") showRating(pane,games);
      const definitions = new Map();
      if (games.length) {
        try {
          const data = await api("/api/test-editor");
          for (const card of data.cards) definitions.set(card.name,card);
        } catch { /* Stats remain readable when the catalogue is unavailable. */ }
      }
      const wins = games.filter(g=>g.won).length;
      const seconds = Math.floor(games.reduce((sum,g)=>sum+g.duration,0)/1000);
      const minutes = Math.floor(seconds/60);
      const cards = new Map();
      for (const game of games) {
        for (const [name,n] of Object.entries(game.plays || {})) cards.set(name,(cards.get(name)||0)+n);
      }
      if(!pane.contains(tabs)) return;
      const totals = node("div","",pane,"record-grid");
      const turns=won=>{
        const values=games.filter(g=>g.won===won && g.turns!=null).map(g=>g.turns);
        return values.length?Math.min(...values)+" / "+Math.max(...values):"—";
      };
      const peak=key=>games.some(g=>g[key]!=null)?games.reduce((n,g)=>Math.max(n,g[key]||0),0):"—";
      const summary = [
        ["Partite",games.length],["Vittorie / sconfitte",wins+" / "+(games.length-wins)],
        ["Vittorie",games.length ? (100*wins/games.length).toFixed(1)+"%" : "—"],
        ["Tempo in partita",minutes ? Math.floor(minutes/60)+" h "+minutes%60+" min" : seconds+" s"],
        ["Peccato inflitto",games.reduce((sum,g)=>sum+(g.sin||0),0)],
        ["Peccato ricevuto",games.some(g=>g.received!=null)?games.reduce((n,g)=>n+(g.received||0),0):"—"]
      ];
      for (const [label,value] of summary) node("strong",String(value),node("div",label,totals));
      const reset = node("button","Azzera statistiche",tabs,"button button-danger");
      reset.disabled = !all.length;
      const columns = node("div","",pane,"record-columns");
      const best = node("section","",columns);
      node("h3","Primati sul campo",best);
      for (const [stat,label] of [["strength","✦ Attacco"],["faith","◈ Fede"]]) {
        const peak = games.map(g=>g.peaks[stat]).filter(Boolean).sort((a,b)=>b.value-a.value)[0];
        if (peak) recordCard(best,definitions.get(peak.name)||{name:peak.name,card_type:"Santo"},label,peak.value);
        else node("p",label+"  ·  Nessun primato",best);
      }
      for(const [label,value] of [
        ["Massimo inflitto in un colpo",peak("hit")],["Massimo ricevuto non letale",peak("survived")],
        ["Turni · vittoria più breve / lunga",turns(true)],["Turni · sconfitta più breve / lunga",turns(false)],
      ]){
        const row=node("div",label,best,"field-record");
        node("b",String(value),row);
      }
      const popular = node("section","",columns);
      node("h3","Carte più giocate",popular);
      if (!cards.size) node("p","Concludi un duello per iniziare la classifica.",popular);
      [...cards].sort((a,b)=>b[1]-a[1]).slice(0,5).forEach(([name,count],index)=>
        recordCard(popular,definitions.get(name)||{name,card_type:"Carta"},"N° "+(index+1),"×"+count));
      const recent = node("section","",columns);
      node("h3","Ultime 10 partite",recent);
      for (const game of games.slice(0,10)) {
        const line = node("p","",recent);
        node("b",game.won ? "Vinta" : "Persa",line,game.won ? "win" : "loss");
        line.append("  ·  "+new Date(game.id).toLocaleDateString("it")+"  ·  "+game.opponent+"  ·  "+game.mode.toUpperCase()+(game.rating?" · "+signed(game.rating.delta)+" ELO":""));
        line.dataset.tip=line.textContent;
      }
      const rankings=node("div","",pane,"favorite-tables");
      showFavorites(rankings,games,true);
      showFavorites(rankings,games,false);
      totals.dataset.tip="Duelli IA e online, rese incluse. Tempo comprensivo delle pause. Il Peccato include solo le fonti attribuite.";
      reset.onclick = async () => {
        if (!confirm("Azzerare tutte le statistiche, ELO, achievement e medaglie del profilo? Storico e replay saranno conservati.")) return;
        try { await access("clear","stats"); profiles.resetBadges(); await statistics(); }
        catch { pane.textContent = "Impossibile azzerare le statistiche."; }
      };
    } catch { pane.textContent = "Statistiche locali non disponibili."; }
  }
  $("#menu-statistics").onclick = () => {
    $("#main-menu-dialog").close();
    $("#statistics").showModal();
    statistics();
  };
  $("#statistics").onclose = openMainMenu;
  panel.onclose = () => { clearInterval(timer); openMainMenu(); };
  return {start,record,stats:()=>access("getAll","stats"),medals:async()=>milestones(await access("getAll","stats")),stop:()=>{ recording = null; }};
})();