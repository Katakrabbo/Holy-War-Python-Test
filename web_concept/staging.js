const staging = (() => {
  const picker = $("#deck-picker"), query = $("#deck-query"), filter = $("#deck-faith");
  const results = $("#deck-results"), confirm = $("#choose-deck");
  const selectIds = ["player-deck","opponent-deck","online-player-deck"];
  const crests = {
    "Animismo":["building","#88e1ad"],"Cristianesimo":["saint","#ffe1a3"],
    "Mitologia Norrena":["artifact","#99dafa"],"Egiziane":["blessing","#ffbb74"],
    "Ph-DakGaph":["innate","#d0aaff"],"Ombre Maya":["curse","#66eac6"],
    "Taoismo":["innate","#e6eaff"]
  };
  let decks = [], active, pending, visible = [], listings = [];
  const aiMode = $("#ai-deck-mode");
  const randomDeck = {name:"Casuale", religion:"Dalla tua libreria"};
  const eliteDeck = {name:"Casuale Elite", religion:"33 mazzi riservati all’IA"};
  function isAiPicker(select) {
    return select.id === "opponent-deck" && $("#game-mode").value === "ai";
  }
  function selectedDeck(select) {
    if (isAiPicker(select) && aiMode.value !== "manual") {
      return aiMode.value === "elite" ? eliteDeck : randomDeck;
    }
    return decks.find(d=>d.id===select.value);
  }
  function opponentSelection() {
    const select = $("#opponent-deck");
    if (!isAiPicker(select)) return {opponent_deck:select.value};
    if (aiMode.value === "manual") return {ai_deck_mode:"manual",opponent_deck:select.value};
    return {ai_deck_mode:aiMode.value};
  }
  aiMode.onchange = () => updateCover($("#opponent-deck"));
  function element(tag, parent, text="", cls="") {
    const node = document.createElement(tag);
    node.className = cls;
    node.textContent = text;
    parent.append(node);
    return node;
  }
  function cover(node, deck) {
    node.replaceChildren();
    if (!deck) {
      node.textContent = "Nessun mazzo disponibile";
      return;
    }
    const [theme,color] = crests[deck.religion] || ["artifact","#dfccab"];
    node.style.setProperty("--foil",color);
    const emblem = element("span",node,"","deck-emblem");
    emblem.innerHTML = crestFor(theme);
    const info = element("span",node,"","deck-caption");
    element("small",info,deck.religion);
    element("strong",info,deck.name);
    if (deck.cards) element("span",info,deck.count+" carte · "+deck.cards.length+" diverse");
  }
  function updateCover(select) {
    const button = $("#pick-"+select.id);
    const automatic = isAiPicker(select) && aiMode.value !== "manual";
    button.disabled = automatic || !decks.length;
    button.classList.toggle("automatic-deck",automatic);
    cover(button,selectedDeck(select));
    if (automatic) element("span",button,"Sorteggio a ogni partita","deck-change");
    else if (decks.length) element("span",button,"Cambia mazzo ›","deck-change");
  }
  for (const id of selectIds) {
    const select = $("#"+id);
    const label = select.closest("label");
    label.hidden = true;
    const button = document.createElement("button");
    button.type = "button";
    button.id = "pick-"+id;
    button.className = "deck-cover";
    button.onclick = () => open(select);
    label.after(button);
    select.addEventListener("change",()=>updateCover(select));
  }
  async function resetDecks(entries) {
    const current = decks = entries.map(d=>({...d}));
    try {
      const library = await api("/api/deck-editor");
      if (current !== decks) return;
      const byId = new Map(library.decks.map(d=>[d.id,d.cards]));
      const types = new Map(library.cards.map(c=>[c.name,c.card_type]));
      for (const deck of decks) {
        const cards = byId.get(deck.id);
        if (!cards) continue;
        deck.cards = cards.map(c=>({...c,type:types.get(c.name)||"Carta"}));
        deck.count = cards.reduce((n,c)=>n+c.qty,0);
      }
    } catch { /* The basic deck list remains usable offline. */ }
    selectIds.forEach(id=>updateCover($("#"+id)));
    if (picker.open) draw();
  }
  function open(select) {
    active = select;
    pending = selectedDeck(active);
    $("#picker-owner").textContent = select.id==="online-player-deck" ? "Scelta privata" :
      $(select.id==="player-deck" ? "#player-name" : "#opponent-name").value;
    query.value = "";
    filter.replaceChildren(new Option("Tutte le religioni",""));
    for (const name of [...new Set(decks.map(d=>d.religion))].sort()) filter.add(new Option(name,name));
    draw();
    picker.showModal();
    query.focus();
    results.querySelector("[aria-pressed=true]")?.scrollIntoView({block:"nearest"});
  }
  function preview(deck) {
    pending = deck;
    for (const row of results.querySelectorAll("button")) row.setAttribute("aria-pressed",String(row.dataset.id===deck?.id));
    const summary = $("#deck-summary"), contents = $("#deck-contents");
    summary.replaceChildren();
    contents.replaceChildren();
    confirm.disabled = $("#deck-random").disabled = !deck;
    if (!deck) return;
    cover(summary,deck);
    const groups = new Map();
    for (const card of deck.cards || []) {
      if (!groups.has(card.type)) groups.set(card.type,[]);
      groups.get(card.type).push(card);
    }
    for (const [type,cards] of groups) {
      element("h4",contents,type+" · "+cards.reduce((sum,c)=>sum+c.qty,0));
      for (const card of cards) {
        const line = element("div",contents,card.name);
        element("b",line,"×"+card.qty);
      }
    }
    contents.scrollTop = 0;
  }
  function draw() {
    const text = query.value.trim().toLocaleLowerCase("it");
    visible = decks.filter(d=>(!filter.value || d.religion===filter.value) &&
      [d.name,d.religion,...(d.cards||[]).map(c=>c.name)].join(" ").toLocaleLowerCase("it").includes(text));
    results.replaceChildren();
    if (!visible.length) element("p",results,"Nessun mazzo trovato. Prova a cambiare i filtri.");
    for (const deck of visible) {
      const row = element("button",results,"","deck-row");
      row.dataset.id = deck.id;
      cover(row,deck);
      row.onclick = () => preview(deck);
      row.ondblclick = () => confirm.click();
    }
    preview(visible.includes(pending) ? pending : visible[0]);
    results.scrollTop = 0;
  }
  query.oninput = filter.onchange = draw;
  $("#deck-random").onclick = () => {
    const choices = visible.filter(d=>d!==pending);
    preview(choices[Math.floor(Math.random()*choices.length)] || pending);
    results.querySelector("[aria-pressed=true]")?.scrollIntoView({block:"nearest"});
  };
  confirm.onclick = () => {
    if (!pending) return;
    active.value = pending.id;
    active.dispatchEvent(new Event("change"));
    picker.close();
  };
  function prepare(ai, reset = false) {
    if (ai && reset) aiMode.value = "random";
    $("#ai-deck-options").hidden = !ai;
    $("#opponent-name").closest("label").hidden = ai;
    $("#duel-mode").textContent = ai ? "Giocatore singolo" : "Duello locale";
    $(".setup-intro").textContent = ai ? "Scegli il tuo mazzo. Per il Custode puoi usare la tua libreria o sfidare uno dei 33 mazzi Elite." :
      "Il campo ruota verso chi ha il turno. Scegliete un mazzo a testa.";
    $("#opponent-setup legend").textContent = ai ? "Avversario · IA" : "Giocatore 2";
    for (const id of selectIds.slice(0,2)) updateCover($("#"+id));
  }

  function showRooms() {
    const text = $("#room-query").value.trim().toLowerCase(), access = $("#room-visibility").value;
    const list = $("#room-list");
    const filtered = listings.filter(r=>(!text || [r.roomName,...r.names].join(" ").toLowerCase().includes(text)) &&
      (!access || (access==="locked")===!!r.passwordProtected) && (!$("#room-free").checked || r.members<r.maxMembers));
    $("#browser-status").textContent = filtered.length+" / "+listings.length+" stanze · Aggiornamento automatico";
    list.replaceChildren();
    if (!filtered.length) element("p",list,listings.length ? "Nessuna stanza corrisponde ai filtri." :
      "Nessuna stanza disponibile. Crea una partita per ospitare il primo duello.","empty-room-list");
    for (const room of filtered) {
      const row = element("article",list,"","room-entry");
      const info = element("div",row);
      element("strong",info,room.roomName);
      element("small",info,room.passwordProtected ? "Con password" : "Accesso libero");
      const people = element("div",row,room.members+" / "+room.maxMembers+" partecipanti");
      const scores=String(room.playerRanks||"").split("|");
      room.names.forEach((name,i)=>{
        const line=element("div",people,"","listed-player");
        element("span",line,name);
        if(/^\d+,\d+$/.test(scores[i])){
          const [elo,peak]=scores[i].split(",").map(Number);
          line.append(profiles.ranks({elo,peak,compact:true}));
        }
      });
      const full = room.members>=room.maxMembers;
      element("span",row,full ? "Completa" : ({started:"In partita",deck_select:"Scelta mazzi"})[room.phase] || "In attesa","room-phase");
      const watch = ["started","deck_select"].includes(room.phase);
      const join = element("button",row,watch ? "Osserva" : "Entra","button button-primary");
      join.disabled = full;
      join.onclick = () => beginJoinRoom(room);
    }
  }
  function rooms(data) {
    const next = data.map(r=>({...r,names:Array.isArray(r.playerNames) ? r.playerNames : (r.playerNames||"").split("|")}));
    const changed = JSON.stringify(next)!==JSON.stringify(listings);
    listings = next;
    if (changed || !$("#room-list").childElementCount || !$("#browser-status").textContent.includes("Aggiornamento automatico")) showRooms();
  }
  for (const id of ["room-query","room-visibility","room-free"]) $("#"+id).oninput = showRooms;
  function lobby(status,previousPhase) {
    const people = status.participants || [];
    const seated = ["player1","player2"].every(role=>people.some(p=>p.role===role));
    const assigned = seated && people.every(p=>p.role);
    const choosing = status.phase==="deck_select";
    const local = people.find(p=>p.is_local);
    $("#room-status").hidden = !status.message || ["Ruoli aggiornati.","Ogni giocatore scelga il proprio mazzo.","Mazzo confermato."].includes(status.message);
    const waiting = people.filter(p=>!p.role).map(p=>p.name);
    const standing=$("#waiting-profiles");
    const unseated=people.filter(p=>!p.role || p.role==="spectator");
    const key=JSON.stringify(unseated);
    if(standing.dataset.key!==key){
      standing.dataset.key=key;
      standing.replaceChildren();
      for(const player of unseated){
        const card=element("div",standing,"","waiting-person");
        profiles.seatProfile(card,player);
        element("small",card,player.role==="spectator"?"Spettatore":player.is_host?"Host":"In attesa");
      }
    }
    $("#proceed-room").disabled = !assigned;
    $$("#room-progress li").forEach((item,i)=>item.classList.toggle("current",i===(choosing?1:status.playing?2:0)));
    for (const seat of $$("[data-room-role]")) {
      const role = seat.dataset.roomRole;
      const occupant = people.find(p=>p.role===role);
      const mine = role===status.player_role;
      const watch = role==="spectator";
      seat.setAttribute("aria-pressed",String(mine));
      seat.disabled = status.phase!=="waiting" || mine || (watch ? !seated || ["player1","player2"].includes(status.player_role) : !!occupant);
      if(!watch) profiles.seatProfile($("#role-"+role),occupant);
      const badge = seat.querySelector("small") || element("small",seat);
      badge.textContent = watch ? (mine ? "Stai osservando" : seated ? "" : "Disponibile dopo i due giocatori") :
        [mine && "Tu",occupant?.is_host && "Host",!occupant ? "Siediti qui" : choosing ? (occupant.ready ? "Pronto" : "Sceglie il mazzo") : ""].filter(Boolean).join(" · ");
      seat.classList.toggle("ready",!!occupant?.ready && !watch);
    }
    if (choosing && previousPhase!==status.phase) updateCover($("#online-player-deck"));
    $("#confirm-online-deck").disabled = !decks.length;
    $("#confirm-online-deck").textContent = local?.ready ? "Aggiorna conferma" : "Conferma mazzo";
    $("#room-guidance").textContent = status.phase==="authenticating" ? "Connessione con l'host..." : choosing ?
      (!$("#start-online-match").disabled ? (status.is_host ? "Entrambi pronti. Puoi avviare il duello." : "In attesa dell’avvio da parte dell’host.") :
        status.player_role==="spectator" ? "I giocatori stanno scegliendo i mazzi." :
        local?.ready ? "Mazzo confermato. Se lo cambi, conferma di nuovo." : "Scegli e conferma il tuo mazzo. La scelta resta privata.") :
      (!status.player_role ? "Scegli il tuo posto." : !seated ? "In attesa del secondo giocatore." :
        waiting.length ? "Devono scegliere un ruolo · "+waiting.join(", ") :
        status.is_host ? "Posti assegnati. Procedi alla scelta dei mazzi." : "In attesa dell’host.");
  }
  return {resetDecks,prepare,opponentSelection,rooms,lobby};
})();
