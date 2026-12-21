// Save only the view already shown to the player. Never request hidden hands.
const matchArchive = (() => {
  const panel = $("#archive");
  let recording, timer, database;
  function openDatabase() {
    if (!database) database = new Promise((resolve, reject) => {
      const request = indexedDB.open("holywar-matches", 1);
      request.onupgradeneeded = () => request.result.createObjectStore("games", {keyPath:"id"});
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
    return database;
  }
  async function access(method, ...args) {
    const db = await openDatabase();
    return new Promise((resolve, reject) => {
      const tx = db.transaction("games", method === "getAll" ? "readonly" : "readwrite");
      const request = tx.objectStore("games")[method](...args);
      tx.oncomplete = () => resolve(request.result);
      tx.onabort = () => reject(tx.error);
    });
  }
  function start() {
    recording = {id: Date.now(), frames: []};
  }
  function record(game) {
    if (!recording || game.spectator || !["ai","local","online"].includes(game.mode)) return;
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
    access("put",recording).catch(() => setMessage("Storico locale non disponibile.",true));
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
  $("#menu-history").onclick = () => {
    $("#main-menu-dialog").close();
    panel.showModal();
    list();
  };
  panel.onclose = () => { clearInterval(timer); openMainMenu(); };
  return {start,record,stop:()=>{ recording = null; }};
})();