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
    const stats = {
      id:recording.id, mode:game.mode, duration:Math.max(0,Date.now()-recording.id),
      won:game.players[game.winner]?.index === seat, opponent:game.players.find(p=>p.index!==seat).name,
      peaks:recording.peaks, gear:recording.gear || 0, religion:player.religion, finalSin:player.sin,
      resigned:game.surrendered != null, ...game.totals?.[seat]
    };
    Promise.all([access("put","games",recording),access("put","stats",stats)])
      .then(async () => {
        const games = (await access("getAll","stats")).reverse();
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
          " · " + last.players.map(p=>p.name).join(" / ") + " · Vince " + last.winner,matches,"button button-quiet");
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
    catch { $("#medals").textContent = "Traguardi locali non disponibili."; }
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
  async function statistics() {
    const pane = $("#records");
    pane.replaceChildren();
    try {
      const games = (await access("getAll","stats")).reverse();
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
      const totals = node("div","",pane,"record-grid");
      const summary = [
        ["Partite",games.length],["Vittorie / sconfitte",wins+" / "+(games.length-wins)],
        ["Vittorie",games.length ? (100*wins/games.length).toFixed(1)+"%" : "—"],
        ["Tempo in partita",minutes ? Math.floor(minutes/60)+" h "+minutes%60+" min" : seconds+" s"],
        ["Peccato inflitto",games.reduce((sum,g)=>sum+(g.sin||0),0)]
      ];
      for (const [label,value] of summary) node("strong",String(value),node("div",label,totals));
      const reset = node("button","Azzera statistiche",pane,"button button-danger");
      reset.disabled = !games.length;
      const columns = node("div","",pane,"record-columns");
      const best = node("section","",columns);
      node("h3","Primati sul campo",best);
      for (const [stat,label] of [["strength","✦ Attacco"],["faith","◈ Fede"]]) {
        const peak = games.map(g=>g.peaks[stat]).filter(Boolean).sort((a,b)=>b.value-a.value)[0];
        if (peak) recordCard(best,definitions.get(peak.name)||{name:peak.name,card_type:"Santo"},label,peak.value);
        else node("p",label+"  ·  Nessun primato",best);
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
        line.append("  ·  "+new Date(game.id).toLocaleDateString("it")+"  ·  "+game.opponent+"  ·  "+game.mode.toUpperCase());
      }
      node("p","Conta i duelli conclusi su questo dispositivo da quando le statistiche sono attive. In locale segui il giocatore 1. Il tempo include le pause. I primati si basano sui valori visibili a ogni aggiornamento. Il Peccato include solo le fonti attribuite.",pane);
      reset.onclick = async () => {
        if (!confirm("Azzerare statistiche, traguardi e medaglie del profilo? Storico e replay saranno conservati.")) return;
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
  $("#menu-history").onclick = () => {
    $("#main-menu-dialog").close();
    panel.showModal();
    list();
  };
  panel.onclose = () => { clearInterval(timer); openMainMenu(); };
  return {start,record,medals:async()=>milestones(await access("getAll","stats")),stop:()=>{ recording = null; }};
})();