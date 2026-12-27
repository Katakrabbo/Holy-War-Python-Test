const ui = {
  state: null,
  selectedUid: null,
  drag: null,
  placement: null,
  targeting: null,
  contextCard: null,
  effectSelection: null,
  aiTimer: null,
  onlineTimer: null,
  onlineBusy: false,
  browserTimer: null,
  browserBusy: false,
  onlineStateKey: null,
  decisionId: null,
  runtimeSelectionOrder: [],
  deckEditor: null,
  deckDraft: null,
  deckEditorReturn: null,
  deckSelection: new Set(),
  deckValidationTimer: null,
  testEditor: null,
  testDraft: null,
  testStep: 0,
  testPicker: null,
  testStarted: false,
  config: null,
  options: null,
  optionsReturnTo: "main",
  joinTarget: null,
  onlinePhase: null
};

const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];

function showGameScreen() {
  menuMusic.fadeOut();
  $(".app-shell").hidden = false;
}

function hideGameScreen() {
  closeMatchMenus();
  duelMotion.stop();
  $(".app-shell").hidden = true;
  menuMusic.resume();
}

async function api(path, payload) {
  const options = payload === undefined
    ? { headers: { Accept: "application/json" } }
    : {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload)
    };
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.message || `Errore HTTP ${response.status}`);
  return data;
}

function cardTheme(type = "") {
  const normalized = type.toLocaleLowerCase("it");
  if (normalized.includes("innata")) return "innate";
  if (normalized.includes("santo") || normalized.includes("token")) return "saint";
  if (normalized.includes("artefatto")) return "artifact";
  if (normalized.includes("edificio")) return "building";
  if (normalized.includes("benedizione")) return "blessing";
  return "curse";
}

function cardByUid(uid) {
  if (!uid || !ui.state) return null;
  for (const player of ui.state.players) {
    const pools = [player.hand, player.innates || [], player.graveyard, player.excommunicated, player.attack, player.defense, player.artifacts, [player.building]];
    for (const pool of pools) {
      const found = pool.find(card => card?.uid === uid);
      if (found && !found.hidden) return found;
    }
  }
  return null;
}

function setMessage(message, isError = false) {
  if ($("#deck-editor-dialog").open) {
    const feedback = $("#deck-feedback");
    feedback.textContent = message;
    feedback.classList.toggle("error", isError);
    return;
  }
  const live = $("#event-message");
  live.textContent = message || "";
  if (!message) return;
  let toast = $("#game-toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "game-toast";
    document.body.append(toast);
  }
  toast.textContent = message;
  toast.classList.toggle("error", isError);
  toast.classList.add("visible");
  clearTimeout(setMessage.timer);
  setMessage.timer = setTimeout(() => toast.classList.remove("visible"), 2600);
}

function previewStat(label, current, base) {
  if (current == null) return "";
  const currentNumber = Number(current);
  const baseNumber = Number(base);
  let tone = "";
  if (Number.isFinite(currentNumber) && Number.isFinite(baseNumber)) {
    if (currentNumber > baseNumber) tone = " stat-buffed";
    if (currentNumber < baseNumber) tone = " stat-debuffed";
  }
  const original = base == null ? "" : ` <small class="stat-base">(${base})</small>`;
  return `<span>${label} <b class="stat-current${tone}">${current}</b>${original}</span>`;
}

function renderPreview(preview, card) {
  preview.className = `card-preview ${cardTheme(card.type)}`;
  preview.querySelector(".preview-symbol").innerHTML = crestFor(cardTheme(card.type));
  preview.querySelector(".preview-type").innerHTML = cardRank(card);
  preview.querySelector("h2").textContent = card.name;
  const stats = [`<span>Costo <b>${card.cost ?? "–"}</b></span>`];
  if (card.strength != null) stats.push(previewStat("Forza", card.strength, card.base_strength));
  if (card.faith != null) stats.push(previewStat("Fede", card.faith, card.base_faith));
  preview.querySelector(".preview-stats").innerHTML = stats.join("");
  const displayed = preview.querySelectorAll(".stat-current");
  if (card.strength != null) describeStat(displayed[0],card,"strength");
  if (card.faith != null) describeStat(displayed[displayed.length-1],card,"faith");
}

function clearCardSelection() {
  ui.selectedUid = null;
  $$(".board .game-card.selected, .board .mini-card.selected").forEach(node => node.classList.remove("selected"));
}

function showCard(card, element = null) {
  if (!card || card.hidden) return;
  if (ui.selectedUid !== card.uid) clearCardSelection();
  ui.selectedUid = card.uid;
  element?.classList.add("selected");
  renderPreview($("#card-preview"), card);
  showEquipment(card);
  const markers=Object.entries(card.counters||{}).filter(([,n])=>n>0).map(([k,n])=>k+" × "+n);
  $("#preview-effect").textContent = [markers.join(" · "),card.effect].filter(Boolean).join(" — ") || "Nessun testo effetto.";
  $(".inspector").classList.add("open");
}

function makeUnit(card, side, token, label) {
  if (!card) {
    const empty = document.createElement("div");
    empty.className = "empty-slot unit";
    empty.dataset.dropTarget = token;
    empty.dataset.side = side;
    empty.innerHTML = `<span>${label}</span>${isPlaying() ? "<em>Gioca qui</em>" : ""}`;
    return empty;
  }
  const button = document.createElement("button");
  button.type = "button";
  button.className = `game-card saint ${side === "player" ? "own-card" : "enemy-card"}`;
  if (card.can_activate && ui.state.can_act && side === "player" && !ui.state.chain.active) {
    button.classList.add("effect-ready");
    button.dataset.tip = "Effetto attivabile · Tasto destro";
  }
  if (ui.state.can_act && side === "player" && card.attack_targets?.length && !ui.state.chain.active)
    button.classList.add("attack-ready");
  if (card.exhausted) button.classList.add("exhausted");
  button.dataset.uid = card.uid;
  button.dataset.token = token;
  button.dataset.side = side;
  fillCardFace(button, card);
  markEquipment(button, card);
  if (side === "player") button.draggable = isPlaying();
  button.addEventListener("click", () => selectOrTarget(card, button));
  button.addEventListener("contextmenu", event => openContextMenu(event, card, button));
  return button;
}

function renderUnitRow(selector, cards, side, prefix, label) {
  const row = $(selector);
  row.replaceChildren(...cards.map((card, index) => makeUnit(card, side, `${prefix}${index + 1}`, `${label} ${index + 1}`)));
}

function makeSupport(card, side, token, className, building = false) {
  if (!card) {
    const empty = document.createElement("div");
    empty.className = `empty-slot ${building ? "building-slot " : ""}${className}`;
    empty.dataset.dropTarget = token;
    empty.dataset.side = side;
    empty.setAttribute("aria-label", `Slot ${building ? "edificio" : "artefatto"} libero`);
    return empty;
  }
  const button = document.createElement("button");
  button.type = "button";
  button.className = `mini-card ${building ? "building" : "artifact"} ${className}`;
  if (card.can_activate && ui.state.can_act && side === "player" && !ui.state.chain.active) {
    button.classList.add("effect-ready");
    button.dataset.tip = "Effetto attivabile · Tasto destro";
  }
  if (ui.state.can_act && side === "player" && card.attack_targets?.length && !ui.state.chain.active)
    button.classList.add("attack-ready");
  button.dataset.uid = card.uid;
  button.dataset.token = token;
  button.dataset.side = side;
  if (!building && side === "player") button.dataset.dropTarget = token;
  fillCardFace(button, card);
  markEquipment(button, card);
  button.addEventListener("click", () => selectOrTarget(card, button));
  button.addEventListener("contextmenu", event => openContextMenu(event, card, button));
  return button;
}

function renderSupports(selector, player, side) {
  const grid = $(selector);
  const positions = ["artifact-top-left", "artifact-top-right", "artifact-bottom-left", "artifact-bottom-right"];
  const children = player.artifacts.map((card, index) => makeSupport(card, side, `r${index + 1}`, positions[index]));
  children.splice(2, 0, makeSupport(player.building, side, "b", "building-tall", true));
  grid.replaceChildren(...children);
}

function updateHandCard(card, button) {
  button.type = "button";
  button.classList.add("game-card", "hand-card");
  const responding = ui.state.chain?.active;
  const ready = isPlaying() && (responding ? ui.state.can_act && ui.state.chain.quick_cards.includes(card.uid)
    : (ui.state.can_act && card.play_ready) || card.manual_quick);
  button.classList.toggle("playable", Boolean(ready));
  button.classList.toggle("unavailable", !ready);
  button.dataset.tip = ready ? (!ui.state.can_act ? "Clic destro per attivare" : "Giocabile")
    : card.response_event && !responding && !card.play_ready ? "In attesa dell’evento richiesto"
    : !ui.state.can_act ? "Attendi la priorità" :
    responding ? "Risposta non disponibile" : card.blocked_reason || "Requisiti mancanti";
  button.dataset.uid = card.uid;
  button.dataset.side = "player";
  if (!isPlaying()) delete button.dataset.tip;
  button.draggable = isPlaying();
  const face = JSON.stringify(card);
  if (button.cardSnapshot !== face) {
    button.cardSnapshot = face;
    button.replaceChildren();
    fillCardFace(button, card, true);
  }
  button.onclick = () => {
    showCard(card, button);
    if (ui.placement) clearInteractionState();
    if (ready && validPlayTargets(card).length) startPlacement(card);
  };
  button.oncontextmenu = event => openContextMenu(event, card, button);
}

function updateSummary(selector, player) {
  const panel = $(selector);
  panel.querySelector("h2").textContent = player.name;
  const label=panel.querySelector(".identity-row small");
  if(!label.dataset.original) label.dataset.original=label.textContent;
  label.textContent=label.dataset.original;
  delete label.dataset.tip;
  const meter = panel.querySelector(".sin-meter");
  meter.dataset.religion = player.religion || "";
  meter.dataset.tip = [player.religion, "A 100 Peccato perdi la partita"].filter(Boolean).join(" · ");
  meter.classList.toggle("danger", player.sin >= 80);
  meter.querySelector("strong").textContent = player.sin;
  meter.querySelector("progress").value = player.sin;
}

function drawPile(slot, count, top) {
  slot.querySelector("b").textContent = count;
  const face = document.createElement("span");
  face.className = "pile-face";
  face.setAttribute("aria-hidden", "true");
  if (count > 1) face.classList.add("stacked");
  if (!count) face.classList.add("vacant");
  else if (!top || top.hidden) face.classList.add("card-back");
  else {
    const theme = cardTheme(top.type);
    face.classList.add("card-preview", theme);
    face.innerHTML = crestFor(theme);
    const name = document.createElement("strong");
    name.textContent = top.name;
    face.append(name);
    face.removeAttribute("aria-hidden");
  }
  slot.querySelector(".pile-face")?.remove();
  slot.prepend(face);
}

function updateZoneButtons(player, owner) {
  const rail = document.querySelector('.inspectable-zone[data-zone-owner="' + owner + '"]').parentElement;
  drawPile(rail.querySelector(".zone-slot:first-child"), player.deck_count);
  for (const button of rail.querySelectorAll(".inspectable-zone")) {
    const kind = button.dataset.zoneKind;
    const cards = player[kind];
    const locked = Boolean(player[kind + "_acts_as_deck"] || player.field_hidden);
    button.dataset.deckReplacement = String(locked);
    button.classList.toggle("zone-locked", locked);
    button.disabled = locked;
    button.setAttribute("aria-disabled", String(locked));
    drawPile(button, cards.length, locked ? null : cards.at(-1));
    const dialog = $("#zone-dialog");
    if (locked && dialog.open && dialog.dataset.owner === owner && dialog.dataset.kind === kind) dialog.close();
  }
}

function renderEnemyHand(enemy) {
  const hand = $(".enemy-hand");
  const count = enemy.hand_count;
  const cards = Array.from({ length: count }, (_, index) => {
    const back = document.createElement("article");
    back.className = "card card-back";
    back.setAttribute("aria-label", "Carta avversaria coperta");
    const position = count <= 1 ? 0 : (index / (count - 1)) * 2 - 1;
    back.style.setProperty("--fan-angle", `${position * 11}deg`);
    back.style.setProperty("--fan-y", `${Math.abs(position) * 6}px`);
    return back;
  });
  const caption = document.createElement("span");
  caption.className = "zone-caption";
  caption.textContent = `Mano avversario · ${enemy.hand_count} carte`;
  hand.replaceChildren(...cards, caption);
}

function renderLog(logs) {
  const list = $("#match-log .game-log");
  list.replaceChildren(...[...logs].reverse().map((message, index) => {
    const item = document.createElement("li");
    const time = document.createElement("time");
    time.textContent = index === 0 ? "Ora" : "#" + (logs.length - index);
    if (/distrutt|peccato|danno/i.test(message)) item.classList.add("loss");
    else if (/gioca|evoca|attiva|equipagg/i.test(message)) item.classList.add("entry");
    item.append(time, document.createTextNode(message));
    return item;
  }));
}

function captureTable() {
  const cards = new Map();
  for (const node of $$(".board [data-uid]")) {
    cards.set(node.dataset.uid, {node, rect:node.getBoundingClientRect()});
  }
  return cards;
}

function animateTable(before, skip) {
  if (reduceMotion()) return;
  const after = captureTable();
  for (const [uid, {node, rect}] of after) {
    if (skip.has(uid)) continue;
    const old = before.get(uid);
    if (!old || old.node.dataset.token !== node.dataset.token) {
      const rival = !old && node.dataset.side === "opponent";
      const origin = rival ? $(".enemy-hand").getBoundingClientRect() : old?.rect;
      const dx = origin ? origin.left + (origin.width - rect.width)/2 - rect.left : 0;
      const dy = origin ? origin.top - rect.top : 22;
      gameFrames.animate(node,[{translate:dx+"px "+dy+"px",opacity:.25,scale:.82},
        {translate:"0 0",opacity:1,scale:1}], {duration:rival ? 740 : 340,easing:"ease-out"});
    } else if (node.textContent !== old.node.textContent) {
      gameFrames.animate(node,[{filter:"brightness(2)"},{filter:"brightness(1)"}], 380);
    }
  }
  for (const [uid,{node,rect}] of before) {
    if (skip.has(uid) || after.has(uid) || node.classList.contains("hand-card")) continue;
    const ghost = node.cloneNode(true);
    ghost.inert = true;
    ghost.removeAttribute("data-uid");
    Object.assign(ghost.style,{position:"fixed",left:rect.left+"px",top:rect.top+"px",
      width:rect.width+"px",height:rect.height+"px",pointerEvents:"none",zIndex:25});
    document.body.append(ghost);
    const fade = gameFrames.animate(ghost,[{opacity:.95},{opacity:0,translate:"0 -24px",scale:.7}],300);
    fade.finished.finally(() => ghost.remove());
  }
}

function render(data, onlineStateKey) {
  if (!data?.game) return;
  showGameScreen();
  $("#card-context-menu").hidden = true;
  const previous = ui.state;
  const oldCards = captureTable();
  ui.state = data.game;
  if (previous?.match_id !== ui.state.match_id || (previous?.winner == null && ui.state.winner != null)) {
    clearCardSelection();
    clearInteractionState();
    closeMatchMenus();
  }
  updateMatchMenu();
  if (ui.state.mode === "online") ui.onlineStateKey = onlineStateKey ?? JSON.stringify(ui.state);
  if(shiftOwner && shiftOwner.match_id!==ui.state.match_id){
    shiftOwner=null;
    shiftKeys.clear();
  }
  statHint.hidden = true;
  matchArchive.record(ui.state);
  window.updatePractice(ui.state);
  const player = ui.state.players[0];
  const enemy = ui.state.players[1];
  $("#preparation-fog").hidden = !enemy.field_hidden;
  updateSummary(".own-summary", player);
  updateSummary(".opponent-summary", enemy);
  updateZoneButtons(player, "player");
  updateZoneButtons(enemy, "opponent");
  renderEnemyHand(enemy);
  renderUnitRow(".enemy-defense-line .unit-row", enemy.defense, "opponent", "d", "Difesa");
  renderUnitRow(".enemy-attack-line .unit-row", enemy.attack, "opponent", "a", "Attacco");
  renderUnitRow(".player-attack-line .unit-row", player.attack, "player", "a", "Attacco");
  renderUnitRow(".player-defense-line .unit-row", player.defense, "player", "d", "Difesa");
  renderSupports(".enemy-support", enemy, "opponent");
  renderSupports(".own-support", player, "player");
  const hand = $(".hand-cards");
  hand.style.setProperty("--hand-count", String(Math.max(1, player.hand.length)));
  $("#hand-label").textContent = "La tua mano · " + player.hand.length;
  // Keep the focused button mounted across opponent actions.
  const existing = new Map(Array.from(hand.children, node => [node.dataset.uid, node]));
  for (const [i, card] of player.hand.entries()) {
    const button = existing.get(card.uid) || document.createElement("button");
    updateHandCard(card, button);
    existing.delete(card.uid);
    if (hand.children[i] !== button) hand.insertBefore(button, hand.children[i] || null);
  }
  for (const button of existing.values()) button.remove();
  renderInnates(ui.state.players);
  profiles.render(ui.state);
  const skip = duelMotion.run(previous, ui.state, oldCards, captureTable());
  presentActions(previous, ui.state);
  renderLog(ui.state.logs);
  if (previous?.match_id === ui.state.match_id && previous?.viewer_index === ui.state.viewer_index) animateTable(oldCards, skip);

  const active = ui.state.players[ui.state.active_player];
  $("#turn-label").textContent = ui.state.winner == null
    ? (ui.state.active_player === 0 ? "Il tuo turno" : `Turno di ${active.name}`)
    : `${ui.state.players[ui.state.winner].name} ha vinto`;
  const phases = {main:"Fase principale", draw:"Pescata", active:"Azione", combat:"Combattimento", end:"Fine turno"};
  $("#phase-label").textContent = `${ui.state.preparation ? "Preparazione" : phases[ui.state.phase] || ui.state.phase} · Turno ${ui.state.turn}`;
  $("#inspiration-owner").textContent = active.name;
  $("#inspiration-value").textContent = active.inspiration;
  const maxInspiration = Math.max(10, active.inspiration);
  $("#inspiration-gauge").style.setProperty("--value", String((active.inspiration / maxInspiration) * 100));
  $("#inspiration-gauge").setAttribute("aria-valuenow", String(active.inspiration));
  $("#end-turn-button").disabled = !ui.state.can_act;
  $("#end-turn-button").textContent = ui.state.can_act ? "Termina turno" : "Attendi…";
  const chainPass = $("#chain-pass-button");
  chainPass.hidden = !isPlaying() || !ui.state.chain?.active || ui.state.chain.priority !== 0;
  $("#end-turn-button").hidden = !isPlaying() || Boolean(ui.state.chain?.active);
  updateChainButtons();
  const bar = $("#response-bar");
  bar.hidden = chainPass.hidden || !ui.state.can_act;
  const links = (ui.state.events || []).filter(e => e.seq >= ui.state.chain.start_seq);
  const caption = bar.querySelector("strong");
  const reasons = {attack:"Attacco di", spell:"Attivazione di", curse:"Attivazione di",
    saint:"Effetto di", destroy:"Distruzione di", before_destroy:"Salva", target:"Bersaglio",
    sin:"Peccato in arrivo ·", discard:"Scarto di", summon:"Evocazione dal cimitero"};
  caption.textContent = ui.state.chain.event === "sin" ? "Stai per ricevere Peccato" : ui.state.chain.subject
    ? (reasons[ui.state.chain.event] || "Rispondi a") + " " + ui.state.chain.subject : "Puoi rispondere";
  caption.dataset.tip = links.map(e => ui.state.players.find(p=>p.index === e.actor).name + " · " + e.name).join(" → ");
  const responses = ui.state.chain.quick_cards.map(uid =>
    player.hand.find(card => card.uid === uid) || {uid, name:ui.state.chain.subject});
  $("#response-cards").replaceChildren(...responses.map(card => {
    const button = document.createElement("button");
    button.className = "button button-quiet";
    button.textContent = card.name;
    button.onclick = () => beginPlay(card);
    return button;
  }));
  if (ui.state.chain?.active) {
    $("#turn-label").textContent = ui.state.chain.priority === 0 ? "Priorità: rispondi o passa" : "Catena avversaria";
  }

  const coin = ui.state.coin_toss;
  const coinDialog = $("#coin-toss-dialog");
  if (coin?.pending) {
    $("#coin-toss-message").textContent = `${coin.winner_name} ha vinto il lancio della moneta e inizierà per primo.`;
    $("#coin-toss-wait").hidden = !coin.confirmed;
    $("#confirm-coin-toss").hidden = coin.confirmed;
    if (!coinDialog.open) coinDialog.showModal();
  } else if (coinDialog.open) {
    coinDialog.close();
  }

  if (ui.selectedUid) {
    const selected = cardByUid(ui.selectedUid);
    const node = $(`.board [data-uid="${CSS.escape(ui.selectedUid)}"]`);
    if (selected && node) showCard(selected, node);
    else clearCardSelection();
  }
  renderRuntimeDecision(ui.state.decision);
  if (ui.state.winner != null && duelMotion.remaining()) {
    const final = ui.state;
    setTimeout(() => { if (ui.state === final && !$(".app-shell").hidden) showOutcome(final); },duelMotion.remaining());
  } else showOutcome(ui.state);
  const failed = data.ok === false && data.message?.startsWith("Errore durante la risoluzione");
  $("#retry-ai").hidden = !failed || !ui.state.ai_pending;
  clearTimeout(ui.aiTimer);
  if (!failed) scheduleAiStep();
}

$("#retry-ai").onclick = () => {
  $("#retry-ai").hidden = true;
  scheduleAiStep();
};

function scheduleAiStep() {
  clearTimeout(ui.aiTimer);
  ui.aiTimer = null;
  if (!ui.state?.ai_pending || ui.state?.decision || $(".app-shell").hidden) return;
  ui.aiTimer = setTimeout(async () => {
    try {
      if ($(".app-shell").hidden) return;
      if ($("dialog[open]")) return scheduleAiStep();
      const data = await gameRequest("/api/ai-step", {});
      render(data);
      if (data.message && data.message !== "AI passa.") setMessage(data.message, !data.ok);
    } catch (error) {
      setMessage(error.message, true);
    }
  }, (ui.state.chain.active ? 1250 : 1750) * Number(preferences.speed));
}

function showEffectChoicePreview(card, selector) {
  if (!card) return;
  const preview = $(selector);
  preview.className = `effect-choice-preview ${cardTheme(card.type)}`;
  const rank = preview.querySelector(".effect-preview-type");
  rank.innerHTML = cardRank(card);
  if (card.expansion) rank.append((rank.childElementCount ? " · " : "") + card.expansion);
  preview.querySelector("h3").textContent = card.name;
  const stats = preview.querySelector(".effect-preview-stats");
  stats.replaceChildren();
  for (const [label,value] of [["Costo",card.cost],["ATK",card.strength],["Fede",card.faith]]) {
    if (value == null || value === "") continue;
    const field = document.createElement("span");
    field.textContent = label+" "+value;
    stats.append(field);
  }
  preview.querySelector(".effect-preview-text p").textContent = card.effect || "Nessun testo effetto.";
}

function appendSourceEffect(summary, card) {
  if (!card?.effect) return;
  const text = document.createElement("span");
  text.className = "choice-source-effect";
  text.textContent = card.name + " · " + card.effect;
  summary.append(text);
}

function resetEffectChoicePreview(selector) {
  const preview = $(selector);
  preview.className = "effect-choice-preview";
  preview.querySelector(".effect-preview-type").textContent = "ANTEPRIMA CARTA";
  preview.querySelector("h3").textContent = "Passa sopra una carta";
  preview.querySelector(".effect-preview-stats").replaceChildren();
  preview.querySelector(".effect-preview-text p").textContent = "Qui vedrai tutte le informazioni della carta prima di selezionarla.";
}

function makeEffectChoiceContent(option) {
  if (!option.card) return document.createTextNode(option.label);
  const content = document.createElement("span");
  content.className = "effect-choice-card";
  const name = document.createElement("strong");
  name.textContent = option.card.name;
  const location = document.createElement("small");
  location.textContent = option.label.includes(" · ") ? option.label.split(" · ").slice(1).join(" · ") : option.label;
  if (option.zone) location.textContent = option.zone;
  content.append(location, name);
  if (option.card.strength != null) {
    const stats = document.createElement("span");
    stats.className = "effect-choice-stats";
    stats.textContent = "✦ "+option.card.strength+"   ◈ "+option.card.faith;
    content.append(stats);
  }
  return content;
}

function renderInnates(players) {
  const field = $(".battlefield");
  field.querySelectorAll(".innate-seals").forEach(n=>n.remove());
  players.forEach((player,i)=>{
    const cards=player.innates||[];
    field.classList.toggle(i?"rival-innate":"own-innate",cards.length>0);
    if(!cards.length) return;
    const bar=document.createElement("div");
    bar.className="innate-seals "+(i?"rival":"own");
    for(const card of cards){
      const button=document.createElement("button");
      button.type="button";
      button.innerHTML=crestFor("innate");
      button.setAttribute("aria-label","Innata di "+player.name+" · "+card.name);
      button.onclick=()=>showCard(card);
      button.dataset.token="innate"+card.uid;
      button.dataset.side=i?"enemy":"player";
      if(!i && card.can_activate && ui.state.can_act) {
        button.classList.add("effect-ready");
        button.title="Attiva effetto con il tasto destro";
        button.oncontextmenu=event=>openContextMenu(event,card,button);
      }
      bar.append(button);
    }
    field.querySelector(i ? ".enemy-support" : ".own-support").append(bar);
  });
}

function placeSummon(decision){
  const slots=decision.options.map(option=>({
    option, slot:$$(".battlefield [data-side=player][data-drop-target]").find(n=>n.dataset.dropTarget===String(option.value).toLowerCase())
  }));
  if(!slots.length || slots.some(s=>!s.slot)) return false;
  const prompt=document.createElement("div");
  prompt.className="summon-prompt";
  prompt.setAttribute("role","status");
  prompt.textContent=(slots[0].option.card?.name || decision.prompt)+" · Scegli una posizione illuminata";
  $(".battlefield").append(prompt);
  const choose=async value=>{
    $$(".summon-pick,.summon-prompt button").forEach(b=>b.disabled=true);
    await submitRuntimeDecision(value);
    $$(".summon-pick,.summon-prompt button").forEach(b=>b.disabled=false);
  };
  if(decision.allow_cancel){
    const skip=document.createElement("button");
    skip.textContent="Salta";
    skip.onclick=()=>choose(null);
    prompt.append(skip);
  }
  for(const {slot,option} of slots){
    const b=document.createElement("button");
    b.className="summon-pick";
    b.type="button";
    b.textContent=option.label;
    b.onclick=e=>{e.stopPropagation(); choose(option.value);};
    slot.append(b);
  }
  slots[0].slot.querySelector("button").focus({preventScroll:true});
  return true;
}

function renderDeckOrder(list, options) {
  let dragged = null;
  const rows = options.map(option => {
    const row = document.createElement("div");
    row.className = "deck-order-row";
    row.draggable = true;
    const number = document.createElement("b");
    const name = document.createElement("button");
    name.type = "button";
    name.className = "order-card";
    name.textContent = option.card?.name || option.label;
    const preview = () => showEffectChoicePreview(option.card, "#runtime-choice-preview");
    row.onmouseenter = name.onclick = name.onfocus = preview;
    row.append(number, name);
    for (const step of [-1, 1]) {
      const arrow = document.createElement("button");
      arrow.type = "button";
      arrow.textContent = step < 0 ? "↑" : "↓";
      arrow.setAttribute("aria-label", (step < 0 ? "Sposta su " : "Sposta giù ") + name.textContent);
      arrow.onclick = () => move(row, rows.indexOf(row) + step);
      row.append(arrow);
    }
    row.ondragstart = event => {
      dragged = row;
      event.dataTransfer.setData("text/plain", String(option.value));
      event.dataTransfer.effectAllowed = "move";
    };
    row.ondragover = event => {
      if (dragged) event.preventDefault();
    };
    row.ondrop = event => {
      event.preventDefault();
      if (dragged) move(dragged, rows.indexOf(row));
    };
    row.ondragend = () => { dragged = null; };
    return row;
  });
  ui.runtimeSelectionOrder = options.map(option => option.value);
  function move(row, to) {
    const from = rows.indexOf(row);
    if (to < 0 || to >= rows.length || from === to) return;
    rows.splice(to, 0, ...rows.splice(from, 1));
    const order = ui.runtimeSelectionOrder;
    order.splice(to, 0, ...order.splice(from, 1));
    refresh();
    row.querySelector(".order-card").focus();
    row.scrollIntoView({block:"nearest"});
  }
  function refresh() {
    rows.forEach((row, i) => {
      row.firstChild.textContent = i + 1;
      row.children[2].disabled = i === 0;
      row.children[3].disabled = i === rows.length - 1;
    });
    list.replaceChildren(...rows);
  }
  refresh();
}

function renderCounterChoices(list, decision, confirm) {
  const payment = ui.counterPayment = {};
  let total = 0;
  const update = () => {
    confirm.disabled = total < decision.minimum || total > decision.maximum;
    confirm.textContent = `Conferma (${total}/${decision.maximum})`;
  };
  update();
  list.replaceChildren(...decision.options.map(option => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "effect-choice counter-choice";
    const badge = document.createElement("strong");
    button.append(makeEffectChoiceContent(option), badge);
    const change = delta => {
      const count = (payment[option.value] || 0) + delta;
      if (count < 0 || count > option.available || total + delta > decision.maximum) return;
      payment[option.value] = count;
      total += delta;
      badge.textContent = `${count} / ${option.available}`;
      button.classList.toggle("allocated", count > 0);
      update();
    };
    change(0);
    button.onclick = () => change(1);
    button.oncontextmenu = event => {
      event.preventDefault();
      change(-1);
    };
    button.onkeydown = event => {
      if (event.key === "-") change(-1);
    };
    button.onmouseenter = button.onfocus = () => showEffectChoicePreview(option.card, "#runtime-choice-preview");
    return button;
  }));
}

function renderRuntimeDecision(decision) {
  $$(".summon-pick,.summon-prompt").forEach(n=>n.remove());
  const dialog = $("#runtime-decision-dialog");
  if (!decision) {
    ui.decisionId = null;
    ui.runtimeSelectionOrder = [];
    if (dialog.open) dialog.close();
    return;
  }
  if(decision.kind==="summon_slot" && placeSummon(decision)){
    if(dialog.open) dialog.close();
    ui.decisionId=decision.id;
    return;
  }
  if (ui.decisionId === decision.id && dialog.open) return;
  ui.decisionId = decision.id;
  ui.runtimeSelectionOrder = [];
  $("#runtime-decision-title").textContent = decision.title || "Scelta richiesta";
  $("#runtime-decision-prompt").textContent = decision.prompt || "Completa la scelta per continuare.";
  resetEffectChoicePreview("#runtime-choice-preview");
  const options = $("#runtime-decision-options");
  options.scrollTop = 0;
  options.classList.toggle("reveal-choice-list", decision.kind === "reveal");
  $("#confirm-runtime-decision").textContent = decision.kind === "reveal" ? "Continua" : (decision.kind === "summon_slot" ? "Evoca qui" : "Conferma");
  const confirm = $("#confirm-runtime-decision");
  const updateCount = () => {
    const fixed = decision.maximum > 1 && decision.minimum === decision.maximum;
    confirm.disabled = fixed && ui.runtimeSelectionOrder.length !== decision.maximum;
    if (fixed) confirm.textContent = `Conferma (${ui.runtimeSelectionOrder.length}/${decision.maximum})`;
  };
  updateCount();
  if (decision.kind === "counters") {
    renderCounterChoices(options, decision, confirm);
  } else if (decision.preserve_order) {
    renderDeckOrder(options, decision.options);
    confirm.disabled = false;
    confirm.textContent = "Conferma ordine";
  } else if (decision.kind === "reveal" && decision.revealed_card) {
    const card = decision.revealed_card;
    const revealed = document.createElement("article");
    revealed.className = "revealed-effect-card";
    revealed.tabIndex = 0;
    const seal = document.createElement("div");
    seal.className = "reveal-seal";
    seal.innerHTML = crestFor(cardTheme(card.type));
    revealed.append(seal,card.name);
    const preview = () => showEffectChoicePreview(card, "#runtime-choice-preview");
    revealed.addEventListener("mouseenter", preview);
    revealed.addEventListener("focus", preview);
    options.replaceChildren(revealed);
    showEffectChoicePreview(card, "#runtime-choice-preview");
  } else {
    options.replaceChildren(...decision.options.map((option, index) => {
      const label = document.createElement("label");
      label.className = "effect-choice";
      const input = document.createElement("input");
      input.type = decision.maximum === 1 ? "radio" : "checkbox";
      input.name = "runtime-decision-option";
      input.dataset.value = JSON.stringify(option.value);
      input.addEventListener("change", () => {
        const value = JSON.parse(input.dataset.value);
        ui.runtimeSelectionOrder = ui.runtimeSelectionOrder.filter(item => item !== value);
        if (input.checked) ui.runtimeSelectionOrder.push(value);
        updateCount();
        if(decision.maximum>1) {
          options.querySelectorAll("input[type=checkbox]").forEach(box=>{
            box.disabled=!box.checked && ui.runtimeSelectionOrder.length>=decision.maximum;
          });
        }
      });
      if (option.card) {
        label.addEventListener("mouseenter", () => showEffectChoicePreview(option.card, "#runtime-choice-preview"));
        input.addEventListener("focus", () => showEffectChoicePreview(option.card, "#runtime-choice-preview"));
      }

      label.append(input, makeEffectChoiceContent(option));
      return label;
    }));
  }
  if (!decision.preserve_order) organizeChoices(options, decision.options);
  const firstCard = decision.options.find(option => option.card)?.card;
  const source = decision.source_card;
  const candidate = decision.revealed_card || firstCard;
  if (source && decision.kind !== "reveal") {
    appendSourceEffect($("#runtime-decision-prompt"), source);
  }
  showEffectChoicePreview(candidate || source, "#runtime-choice-preview");
  $("#cancel-runtime-decision").hidden = !decision.allow_cancel;
  $("#cancel-runtime-decision").textContent = decision.allow_cancel ? "No, salta" : "Salta";
  if (!dialog.open) dialog.showModal();
}

async function submitRuntimeDecision(answer) {
  const decision = ui.state?.decision;
  if (!decision) return;
  try {
    const data = await gameRequest("/api/decision", { id: decision.id, answer });
    ui.decisionId = null;
    if ($("#runtime-decision-dialog").open) $("#runtime-decision-dialog").close();
    render(data);
    setMessage(data.message, !data.ok);
  } catch (error) {
    setMessage(error.message, true);
  }
}

$("#runtime-decision-form").addEventListener("submit", event => {
  event.preventDefault();
  const decision = ui.state?.decision;
  if (!decision) return;
  if (decision.kind === "counters") {
    if (!$("#confirm-runtime-decision").disabled) submitRuntimeDecision(ui.counterPayment);
    return;
  }
  if (decision.kind === "reveal") {
    submitRuntimeDecision("__continue__");
    return;
  }
  if (decision.preserve_order) {
    submitRuntimeDecision(ui.runtimeSelectionOrder.slice());
    return;
  }
  const checked = $$('#runtime-decision-options input:checked');
  if (checked.length < decision.minimum || checked.length > decision.maximum) {
    setMessage(`Seleziona da ${decision.minimum} a ${decision.maximum} opzioni.`, true);
    return;
  }
  const values = checked.map(input => JSON.parse(input.dataset.value));
  submitRuntimeDecision(decision.maximum === 1 ? values[0] : values);
});
$("#cancel-runtime-decision").addEventListener("click", () => submitRuntimeDecision(null));
$("#runtime-decision-dialog").addEventListener("cancel", event => event.preventDefault());

function fitCardName(label) {
  if (!label) return;
  const length = Array.from(label.textContent.trim()).length;
  if (length >= 24) label.classList.add("name-very-long");
  else if (length >= 18) label.classList.add("name-long");
}

// Keep key transitions and game actions in input order, even on a slow connection.
let lastGameRequest=Promise.resolve();
function gameRequest(path,payload){
  const request=lastGameRequest.then(()=>api(path,payload));
  lastGameRequest=request.catch(()=>{});
  return request;
}

let shiftOwner=null;
const shiftKeys=new Set();
function updateChainButtons(){
  const held=shiftOwner?.match_id===ui.state.match_id && shiftOwner?.seat===ui.state.viewer_index;
  const chainEnabled = ui.state.chain?.enabled !== false || held;
  const selectedMode = !chainEnabled ? "disable" : ui.state.chain.auto ? "auto" : "enable";
  for (const mode of ["auto", "enable", "disable"]) {
    const button = $("#chain-" + mode + "-button");
    button.setAttribute("aria-pressed", String(mode === selectedMode));
    button.disabled = held || mode === selectedMode;
  }
}

function sendChainShift(owner,held){
  gameRequest("/api/action",{type:"chain_shift",...owner,held}).then(data=>{
    if(!data.ok) throw new Error(data.message);
  }).catch(error=>{
    if(owner.match_id!==ui.state?.match_id) return;
    if(held && owner===shiftOwner) releaseChainShift();
    setMessage(error.message,true);
  });
}
function releaseChainShift(){
  shiftKeys.clear();
  if(!shiftOwner) return;
  const owner=shiftOwner;
  shiftOwner=null;
  if(ui.state) updateChainButtons();
  sendChainShift(owner,false);
}
window.addEventListener("keydown",event=>{
  if(event.key!=="Shift" || event.repeat) return;
  const game=ui.state;
  if(!game || game.spectator || game.winner!=null || game.chain?.enabled!==false ||
     $(".app-shell").hidden || event.target.closest?.("input,textarea,[contenteditable=true]")) return;
  shiftKeys.add(event.code);
  if(shiftOwner) return;
  shiftOwner={match_id:game.match_id,seat:game.viewer_index};
  updateChainButtons();
  sendChainShift(shiftOwner,true);
});
window.addEventListener("keyup",event=>{
  if(event.key!=="Shift") return;
  shiftKeys.delete(event.code);
  if(!shiftKeys.size) releaseChainShift();
});
window.addEventListener("blur",releaseChainShift);
window.addEventListener("pagehide",releaseChainShift);
document.addEventListener("visibilitychange",()=>{if(document.hidden) releaseChainShift();});

async function sendAction(payload) {
  clearInteractionState();
  try {
    const data = await gameRequest("/api/action", payload);
    render(data);
    setMessage(data.message, !data.ok);
    return data.ok;
  } catch (error) {
    setMessage(error.message, true);
    return false;
  }
}

function validPlayTargets(card) {
  return ui.state.chain.active ? [] : card.placements || [];
}

function lightPlacements(card, targets) {
  for (const slot of $$("[data-drop-target]")) {
    if (slot.dataset.side === card.placement_side && targets.includes(slot.dataset.dropTarget))
      slot.classList.add("drop-valid");
  }
}

document.addEventListener("dragstart", event => {
  const source = event.target.closest("[data-uid]");
  if (!source || !ui.state?.can_act) return event.preventDefault();
  const card = cardByUid(source.dataset.uid);
  if (!card) return event.preventDefault();
  if (source.matches(".hand-card")) {
    if (source.classList.contains("unavailable")) return event.preventDefault();
    if (["Benedizione", "Maledizione"].includes(card.type)) {
      ui.drag = { type: "spell", uid: card.uid };
      $(".battlefield").classList.add("spell-ready");
    } else {
      const targets = validPlayTargets(card);
      if (!targets.length) return event.preventDefault();
      ui.drag = { type: "play", uid: card.uid, targets };
      lightPlacements(card, targets);
    }
  } else if (source.dataset.side === "player" && source.closest(".player-attack-line, .player-defense-line")) {
    const targets = card.attack_targets || [];
    if (!targets.length) return event.preventDefault();
    ui.drag = { type: "attack", source: source.dataset.token, targets };
    if (targets.includes("direct")) {
      $("[data-direct-attack]").classList.add("attack-target");
    }
    $$(".enemy-attack-line [data-uid]")
      .filter(node => targets.includes(node.dataset.token))
      .forEach(node => node.classList.add("drop-valid", "attack-target"));
  } else {
    return event.preventDefault();
  }
  source.classList.add("dragging");
  event.dataTransfer.effectAllowed = "move";
  event.dataTransfer.setData("text/plain", card.uid);
});

function resolveDropElement(event) {
  if (ui.drag?.type === "attack" && ui.drag.targets.includes("direct")) {
    const field = event.target.closest(".battlefield");
    const line = field?.querySelector(".field-divider")?.getBoundingClientRect();
    const enemyHalf = line && event.clientY <= line.top + line.height / 2;
    if (enemyHalf || event.target.closest(".territory-enemy, .enemy-support, .enemy-attack-line, .enemy-defense-line, .opponent-summary")) {
      return $("[data-direct-attack]");
    }
    return null;
  }
  const exact = event.target.closest("[data-drop-target], .attack-target, [data-direct-attack]");
  if (exact) return exact;
  if (ui.drag?.type !== "attack" || !event.target.closest(".enemy-attack-line")) return null;
  const candidates = $$(".enemy-attack-line .attack-target");
  if (!candidates.length) return null;
  return candidates.reduce((nearest, candidate) => {
    const rect = candidate.getBoundingClientRect();
    const distance = Math.abs(event.clientX - (rect.left + rect.width / 2));
    return !nearest || distance < nearest.distance ? { element: candidate, distance } : nearest;
  }, null)?.element || null;
}

function handleSpellDrag(event) {
  if (!event.target.closest(".battlefield")) return;
  event.preventDefault();
  if (event.type === "drop") {
    const card = cardByUid(ui.drag.uid);
    clearInteractionState();
    if (card) beginPlay(card);
  }
}

document.addEventListener("dragover", event => {
  if (!ui.drag) return;
  if (ui.drag.type === "spell") return handleSpellDrag(event);
  const target = resolveDropElement(event);
  const token = target?.dataset.directAttack || target?.dataset.dropTarget || target?.dataset.token;
  if (!target || !ui.drag.targets.includes(token) || (ui.drag.type === "play" && !target.classList.contains("drop-valid"))) return;
  event.preventDefault();
  $$(".drop-hover").forEach(node => node.classList.remove("drop-hover"));
  target.classList.add("drop-hover");
});

document.addEventListener("dragleave", event => event.target.closest(".drop-hover")?.classList.remove("drop-hover"));

document.addEventListener("drop", event => {
  if (!ui.drag) return;
  if (ui.drag.type === "spell") return handleSpellDrag(event);
  const target = resolveDropElement(event);
  const token = target?.dataset.directAttack || target?.dataset.dropTarget || target?.dataset.token;
  if (!target || !ui.drag.targets.includes(token) || (ui.drag.type === "play" && !target.classList.contains("drop-valid"))) return;
  event.preventDefault();
  if (ui.drag.type === "play") {
    const card = cardByUid(ui.drag.uid);
    if (card) beginPlay(card, token);
  } else {
    sendAction({ type: "attack", source: ui.drag.source, target: token === "direct" ? null : token });
  }
});

document.addEventListener("dragend", clearInteractionState);

function clearInteractionState() {
  $(".battlefield").classList.remove("spell-ready");
  $$(".drop-valid, .drop-hover, .attack-target, .dragging").forEach(node => node.classList.remove("drop-valid", "drop-hover", "attack-target", "dragging"));
  ui.drag = null;
  ui.placement = null;
  cancelTargeting();
}

function startPlacement(card) {
  clearInteractionState();
  const targets = validPlayTargets(card);
  ui.placement = { card, targets };
  lightPlacements(card, targets);
  const replacing = card.type === "Artefatto" && targets.some(token =>
    ui.state.players[0].artifacts[Number(token.slice(1)) - 1]);
  setMessage(replacing
    ? "Scegli l’Artefatto da sostituire. Quello selezionato andrà al cimitero."
    : "Scegli uno slot illuminato oppure trascina la carta dalla mano.");
}

document.addEventListener("click", event => {
  if (!ui.placement) return;
  const slot = event.target.closest("[data-drop-target]");
  if (!slot?.classList.contains("drop-valid") || !ui.placement.targets.includes(slot.dataset.dropTarget)) return;
  const { card } = ui.placement;
  const placement = slot.dataset.dropTarget;
  clearInteractionState();
  beginPlay(card, placement);
});

function selectOrTarget(card, element) {
  if (ui.targeting) {
    if (!element?.classList.contains("effect-target")) {
      setMessage("Questa carta non e un bersaglio valido.", true);
      return;
    }
    setTarget(card.uid, element);
    return;
  }
  showCard(card, element);
  const inspector = $(".card-inspector-pane");
  inspector.scrollTop = card.equipment?.length
    ? $("#equipment-list").getBoundingClientRect().top - inspector.getBoundingClientRect().top + inspector.scrollTop - 14
    : 0;
}

function setTarget(uid, element = null) {
  if (!ui.targeting) return;
  $$(".target-selected").forEach(node => node.classList.remove("target-selected"));
  element?.classList.add("target-selected");
  ui.targeting.target = element?.dataset.token || uid;
  $("#targeting-count").textContent = "1/1";
  $("#confirm-targets-button").disabled = false;
}

function startTargeting(action) {
  ui.targeting = { ...action, target: null };
  $$(".battlefield [data-uid]")
    .filter(node => node.dataset.uid !== action.uid)
    .filter(node => action.targetMode !== "own_saint" || (node.dataset.side === "player" && /^[ad]/.test(node.dataset.token)))
    .filter(node => action.targetMode !== "opponent_saint" || (node.dataset.side === "opponent" && /^[ad]/.test(node.dataset.token)))
    .forEach(node => node.classList.add("effect-target"));
  $("#targeting-title").textContent = "Scegli un bersaglio oppure conferma senza bersaglio";
  $("#targeting-count").textContent = "0/1";
  $("#confirm-targets-button").disabled = false;
  $("#targeting-toolbar").hidden = false;
}

function cancelTargeting() {
  $$(".effect-target, .target-selected").forEach(node => node.classList.remove("effect-target", "target-selected"));
  $("#targeting-toolbar").hidden = true;
  ui.targeting = null;
}

$("#confirm-targets-button").addEventListener("click", () => {
  if (!ui.targeting) return;
  const action = ui.targeting;
  const payload = action.kind === "play"
    ? { type: "play", uid: action.uid, target: action.target }
    : { type: "activate", source: action.source, target: action.target };
  sendAction(payload);
});
$("#cancel-targets-button").addEventListener("click", cancelTargeting);

function openContextMenu(event, card, element) {
  event.preventDefault();
  if (ui.placement) clearInteractionState();
  showCard(card, element);
  if (!isPlaying()) return;
  ui.contextCard = { card, element };
  const menu = $("#card-context-menu");
  const isHand = element.matches(".hand-card");
  $("#context-card-name").textContent = card.name;
  $("#activate-effect-button").textContent = isHand
    ? ui.state.chain.active ? "Rispondi" : !ui.state.can_act && card.manual_quick ? "Attiva adesso" : "Gioca carta"
    : "Attiva effetto";
  $("#activate-effect-button").disabled = isHand ? element.classList.contains("unavailable")
    : !ui.state.can_act || !card.can_activate;
  menu.hidden = false;
  const edge = 10;
  menu.style.left = menu.style.top = "0px";
  const {width, height} = menu.getBoundingClientRect();
  const viewport = document.documentElement;
  const x = event.clientX + width + edge > viewport.clientWidth ? event.clientX - width : event.clientX;
  const above = (isHand ? element.getBoundingClientRect().top : event.clientY) - height - edge;
  const y = isHand || event.clientY + height + edge > viewport.clientHeight
    ? above : event.clientY + 6;
  menu.style.left = Math.max(edge, Math.min(x, viewport.clientWidth - width - edge)) + "px";
  menu.style.top = Math.max(edge, Math.min(y, viewport.clientHeight - height - edge)) + "px";
}

function openEffectSelection(card, steps, action) {
  ui.effectSelection = { card, steps, action };
  resetEffectChoicePreview("#effect-choice-preview");
  $("#effect-selection-title").textContent = card.name;
  $("#effect-selection-summary").textContent = steps.length === 1
    ? "Scegli le carte richieste dall'effetto nella zona indicata."
    : "Completa in ordine tutte le scelte richieste dall'effetto.";
  const container = $("#effect-selection-steps");
  container.replaceChildren(...steps.map((step, stepIndex) => {
    const fieldset = document.createElement("fieldset");
    fieldset.className = "effect-selection-step";
    const legend = document.createElement("legend");
    const zone = ({field:"Terreno",deck:"Reliquiario",hand:"Mano",graveyard:"Cimitero",
      excommunicated:"Scomunicate",attack:"Attacco",defense:"Difesa"})[step.zone] || step.zone;
    const types = [...new Set(step.candidates.map(c=>c.card?.type).filter(Boolean))];
    legend.textContent = [steps.length > 1 && "Scelta " + (stepIndex+1), zone,
      types.length === 1 && types[0]].filter(Boolean).join(" · ");
    const rule = document.createElement("p");
    rule.className = "effect-selection-rule";
    rule.textContent = step.prompt || (step.minimum === step.maximum
      ? `Seleziona ${step.minimum} ${step.minimum === 1 ? "carta" : "carte"}.`
      : `Seleziona da ${step.minimum} a ${step.maximum} carte.`);
    const list = document.createElement("div");
    list.className = "effect-choice-list";
    if (!step.candidates.length) {
      const empty = document.createElement("div");
      empty.className = "effect-selection-empty";
      empty.textContent = "Nessuna carta valida disponibile in questa zona.";
      list.append(empty);
    } else {
      step.candidates.forEach(candidate => {
        const label = document.createElement("label");
        label.className = "effect-choice";
        const input = document.createElement("input");
        input.type = step.maximum === 1 ? "radio" : "checkbox";
        input.name = `effect-step-${stepIndex}`;
        input.value = candidate.value;
        input.addEventListener("change", () => {
          const checked = $$(`input[name="effect-step-${stepIndex}"]:checked`);
          if(step.maximum>1) {
            $$('input[name="'+input.name+'"]').forEach(box=>box.disabled=!box.checked && checked.length>=step.maximum);
          }
          if (checked.length > step.maximum) {
            input.checked = false;
            setMessage(`Puoi scegliere al massimo ${step.maximum} carte.`, true);
          }
        });
        if (candidate.card) {
          label.addEventListener("mouseenter", () => showEffectChoicePreview(candidate.card, "#effect-choice-preview"));
          input.addEventListener("focus", () => showEffectChoicePreview(candidate.card, "#effect-choice-preview"));
        }
        label.append(input, makeEffectChoiceContent(candidate));
        list.append(label);
      });
    }
    organizeChoices(list, step.candidates);
    if (!step.minimum && step.candidates.length) {
      const clear = document.createElement("button");
      clear.type = "button";
      clear.className = "clear-selection";
      clear.textContent = "Deseleziona";
      clear.hidden = true;
      list.addEventListener("change",()=>clear.hidden = !list.querySelector("input:checked"));
      clear.onclick = () => {
        list.querySelectorAll("input:checked").forEach(input=>input.checked=false);
        clear.hidden = true;
      };
      rule.append(clear);
    }
    fieldset.append(legend, rule, list);
    return fieldset;
  }));
  container.scrollTop = 0;
  const firstCard = steps.flatMap(step => step.candidates).find(candidate => candidate.card)?.card;
  if (firstCard) appendSourceEffect($("#effect-selection-summary"), card);
  showEffectChoicePreview(firstCard || card, "#effect-choice-preview");
  $("#confirm-effect-selection").disabled = steps.some(step => step.candidates.length < step.minimum || step.maximum < step.minimum);
  $("#effect-selection-dialog").showModal();
}

async function beginPlay(card, placement = "") {
  if (!isPlaying()) return;
  if (ui.state.chain.active) {
    if (!ui.state.chain.quick_cards.includes(card.uid)) return;
    return sendAction({type:"play",uid:card.uid,chain_id:ui.state.chain.id});
  }
  if (!ui.state.can_act && !card.manual_quick) return;
  if (!ui.state.chain.active && card.blocked_reason) return setMessage(card.blocked_reason, true);
  if (!placement && validPlayTargets(card).length) {
    startPlacement(card);
    return;
  }
  if (card.manual_quick && !card.play_requires_target && card.play_targeting === "none") {
    return sendAction({type:"play", uid:card.uid});
  }
  try {
    const options = await api("/api/play-options", { uid: card.uid, placement });
    if (options.steps.length) {
      openEffectSelection(card, options.steps, {
        kind: "play", uid: card.uid, placement: options.placement, formatter: options.formatter, targetPrefix: options.target_prefix
      });
    } else if (card.play_requires_target) {
      // Compatibility path for the few legacy scripts that still use a
      // board-token targeting mode instead of a TargetSpec.
      startTargeting({ kind: "play", uid: card.uid, targetMode: card.play_targeting });
    } else {
      sendAction({ type: "play", uid: card.uid, target: placement || null });
    }
  } catch (error) {
    setMessage(error.message, true);
  }
}

async function beginActivation(card, source) {
  try {
    const options = await api("/api/activate-options", { source });
    if (options.steps.length) {
      openEffectSelection(card, options.steps, { kind: "activate", uid: card.uid, source });
    } else if (options.legacy_requires_target) {
      startTargeting({ kind: "activate", uid: card.uid, source });
    } else {
      sendAction({ type: "activate", source });
    }
  } catch (error) {
    setMessage(error.message, true);
  }
}

$("#effect-selection-form").addEventListener("submit", event => {
  event.preventDefault();
  const selection = ui.effectSelection;
  if (!selection) return;
  const values = [];
  for (let index = 0; index < selection.steps.length; index += 1) {
    const step = selection.steps[index];
    const chosen = $$(`input[name="effect-step-${index}"]:checked`).map(input => input.value);
    if (chosen.length < step.minimum || chosen.length > step.maximum) {
      setMessage(`La scelta ${index + 1} richiede da ${step.minimum} a ${step.maximum} carte.`, true);
      return;
    }
    values.push({ actionIndex: step.action_index, value: chosen.join(",") });
  }
  let target;
  if (selection.action.formatter === "named_steps") {
    target = `${selection.action.targetPrefix}:${values.map((item, index) => `${selection.steps[index].key}=${item.value}`).join(";")}`;
  } else if (selection.action.formatter === "sacrifice") {
    const sacrifices = values.find((item, index) => selection.steps[index]?.key === "sacrifice")?.value || "";
    target = `${selection.action.placement || ""}|sac:${sacrifices}`;
  } else {
    target = values.length === 1 && values[0].value
      ? values[0].value
      : `seq:${values.map(item => `${item.actionIndex}=${item.value}`).join(";;")}`;
  }
  $("#effect-selection-dialog").close();
  ui.effectSelection = null;
  if (selection.action.placement && selection.action.formatter === "standard") {
    target = selection.action.placement + "|effect:" + target;
  }
  const payload = selection.action.kind === "play"
    ? { type: "play", uid: selection.action.uid, target }
    : { type: "activate", source: selection.action.source, target };
  sendAction(payload);
});

$("#activate-effect-button").addEventListener("click", () => {
  const context = ui.contextCard;
  $("#card-context-menu").hidden = true;
  if (!context) return;
  if (context.element.matches(".hand-card")) {
    beginPlay(context.card);
  }
  else {
    const source = context.element.dataset.side === "opponent"
      ? `enemy:${context.element.dataset.token}`
      : context.element.dataset.token;
    beginActivation(context.card, source);
  }
});
$("#inspect-card-button").addEventListener("click", () => {
  if (ui.contextCard) showCard(ui.contextCard.card, ui.contextCard.element);
  $("#card-context-menu").hidden = true;
});
document.addEventListener("pointerdown", event => {
  if (event.target.closest("#card-context-menu")) return;
  $("#card-context-menu").hidden = true;
  if (ui.selectedUid && !event.target.closest(".board .game-card, .board .mini-card")) {
    clearCardSelection();
  }
}, true);

function zoneCards(owner, kind) {
  const player = ui.state.players[owner === "player" ? 0 : 1];
  return kind === "graveyard" ? player.graveyard : player.excommunicated;
}

function showZoneDetail(card, button) {
  $$(".zone-card-entry.active").forEach(node => node.classList.remove("active"));
  button?.classList.add("active");
  const detail=$("#zone-card-detail");
  detail.hidden=false;
  detail.scrollTop=0;
  renderPreview(detail.querySelector(".card-preview"),card);
  $("#zone-preview-effect").textContent=card.effect || "Nessun testo effetto.";
}

function openZone(zone) {
  if (!ui.state || zone.dataset.deckReplacement === "true") return;
  const owner = zone.dataset.zoneOwner;
  const kind = zone.dataset.zoneKind;
  const contents = zoneCards(owner, kind).slice().reverse();
  $("#zone-dialog").dataset.owner = owner;
  $("#zone-dialog").dataset.kind = kind;
  $("#zone-dialog-owner").textContent = owner === "player" ? "LE TUE CARTE" : "CARTE AVVERSARIE";
  $("#zone-dialog-title").textContent = kind === "graveyard" ? "Cimitero" : "Carte scomunicate";
  $("#zone-dialog-summary").textContent = `${contents.length} ${contents.length === 1 ? "carta" : "carte"} in questa zona.`;
  const list = $("#zone-card-list");
  const detail = $("#zone-card-detail");
  list.replaceChildren();
  detail.hidden = true;
  if (!contents.length) {
    const item = document.createElement("li");
    item.className = "empty-zone-message";
    item.textContent = "Questa zona è vuota.";
    list.append(item);
  } else {
    contents.forEach((card, index) => {
      const item = document.createElement("li");
      const button = document.createElement("button");
      button.className = "zone-card-entry";
      button.type = "button";
      button.innerHTML = crestFor(cardTheme(card.type)) + "<small></small><strong></strong>";
      const rank = cardRank(card);
      button.querySelector("small").innerHTML = (index === 0 ? (rank ? "In cima · " : "In cima") : "") + rank;
      button.querySelector("strong").textContent = card.name;
      button.addEventListener("click", () => {
        showZoneDetail(card, button);
        if (ui.targeting) {
          setTarget(card.uid);
          $("#zone-dialog").close();
          setMessage(`${card.name} selezionata come bersaglio.`);
        }
      });
      item.append(button);
      list.append(item);
    });

  }
  $("#zone-dialog").showModal();
  list.scrollTop = 0;
}

$$(".inspectable-zone").forEach(zone => zone.addEventListener("click", () => openZone(zone)));

$("#end-turn-button").addEventListener("click", () => sendAction({ type: "end_turn" }));
$("#chain-pass-button").addEventListener("click", () => sendAction({ type: "chain_pass", chain_id: ui.state.chain.id }));
$("#response-pass").onclick = () => $("#chain-pass-button").click();
$("#chain-auto-button").onclick = () => sendAction({type:"set_chain", enabled:true, auto:true});
$("#chain-enable-button").addEventListener("click", () => sendAction({ type: "set_chain", enabled: true }));
$("#chain-disable-button").addEventListener("click", () => sendAction({ type: "set_chain", enabled: false }));
async function returnToMainMenu() {
  if (!canLeaveMatch()) return;
  clearTimeout(ui.aiTimer);
  clearTimeout(ui.onlineTimer);
  clearTimeout(ui.browserTimer);
  if (ui.state?.mode === "online") {
    roomGeneration++;
    try { await api("/api/multiplayer/leave", {}); }
    catch (error) {
      setMessage(error.message, true);
      pollOnline();
      return;
    }
  }
  ["#player-details", "#result-dialog", "#pause-dialog", "#surrender-dialog", "#rematch-dialog", "#coin-toss-dialog", "#online-room-dialog", "#online-browser-dialog"]
    .forEach(selector => { const dialog = $(selector); if (dialog?.open) dialog.close(); });
  ui.onlineStateKey = null;
  ui.onlinePhase = null;
  openMainMenu();
}
$("#new-game-button").addEventListener("click", returnToMainMenu);

function fillDeckSelect(select, decks, selectedId) {
  const groups = new Map();
  decks.forEach(deck => {
    if (!groups.has(deck.religion)) groups.set(deck.religion, []);
    groups.get(deck.religion).push(deck);
  });
  select.replaceChildren(...[...groups].map(([religion, entries]) => {
    const group = document.createElement("optgroup");
    group.label = religion;
    entries.forEach(deck => {
      const option = document.createElement("option");
      option.value = deck.id;
      option.textContent = deck.name;
      option.selected = deck.id === selectedId;
      group.append(option);
    });
    return group;
  }));
}

function refreshDeckSelects(config) {
  staging.resetDecks(config.decks);
  $("#start-game-button").disabled = !config.decks.length;
  $("#start-game-button").textContent = config.decks.length ? "Inizia partita" : "Recupera un mazzo nel Deck Editor";
  const player = $("#player-deck");
  const opponent = $("#opponent-deck");
  const currentPlayer = player.value || config.defaults.player_deck;
  const currentOpponent = opponent.value || config.defaults.opponent_deck;
  fillDeckSelect(player, config.decks, config.decks.some(deck => deck.id === currentPlayer) ? currentPlayer : config.defaults.player_deck);
  fillDeckSelect(opponent, config.decks, config.decks.some(deck => deck.id === currentOpponent) ? currentOpponent : config.defaults.opponent_deck);
  if ($("#online-player-deck")) fillDeckSelect($("#online-player-deck"), config.decks, currentPlayer);
  if ($("#option-default-deck")) fillDeckSelect($("#option-default-deck"), config.decks, currentPlayer);
}

function preferredDeckId() {
  const saved = ui.options?.default_deck;
  return ui.config?.decks?.some(deck => deck.id === saved) ? saved : ui.config?.defaults?.player_deck;
}

function freshDeckDraft() {
  return { id: null, name: "", religion: ui.deckEditor?.religions?.[0] || "", cards: new Map() };
}

let cleanDeck = "";
function confirmDiscard() {
  return !ui.deckDraft || cleanDeck === JSON.stringify(deckPayload()) ||
    window.confirm("Scartare le modifiche non salvate?");
}

$("#leave-editor").onclick = () => {
  if (confirmDiscard()) $("#deck-editor-dialog").close();
};
$("#deck-editor-dialog").addEventListener("cancel", event => {
  if (!confirmDiscard()) event.preventDefault();
});
$("#find-deck").oninput = renderDeckLibrary;
$("#restore-decks").onclick = async event => {
  const button = event.currentTarget;
  button.disabled = true;
  try {
    const result = await api("/api/deck-editor/restore", {});
    ui.deckEditor = result.editor;
    ui.config = result.config;
    refreshDeckSelects(ui.config);
    $("#find-deck").value = "";
    renderDeckLibrary();
    setMessage(result.message + " I mazzi già presenti sono invariati.");
  } catch (error) { setMessage(error.message, true); }
  finally { button.disabled = false; }
};

function renderDeckStats(cards) {
  const counts = Array(11).fill(0);
  let cost = 0, total = 0, saints = 0;
  for (const card of cards) {
    const qty = ui.deckDraft.cards.get(card.name);
    const value = Math.max(0, Number(card.faith) || 0);
    counts[Math.min(10, value)] += qty;
    total += qty;
    cost += value * qty;
    if (card.card_type === "Santo") saints += qty;
  }
  const stats = $("#deck-stats");
  stats.replaceChildren();
  const summary = document.createElement("strong");
  summary.textContent = `Santi ${saints} · Media ${(cost / (total || 1)).toLocaleString("it", { maximumFractionDigits: 2 })}`;
  const bars = document.createElement("div");
  bars.className = "curve";
  counts.forEach((n, i) => {
    const bar = document.createElement("span");
    const label = i === 10 ? "10+" : String(i);
    bar.style.setProperty("--bar", (100 * n / Math.max(1, ...counts)) + "%");
    bar.innerHTML = `<b>${n}</b>${label}`;
    bar.dataset.tip = `${n} carte da ${label} Ispirazione base`;
    bars.append(bar);
  });
  stats.append(summary, "Ispirazione base", bars);
}

function loadDeckDraft(deck = null) {
  ui.deckDraft = freshDeckDraft();
  if (deck) {
    ui.deckDraft.id = deck.id;
    ui.deckDraft.name = deck.name;
    ui.deckDraft.religion = deck.religion;
    (deck.cards || []).forEach(entry => ui.deckDraft.cards.set(entry.name, Number(entry.qty) || 0));
  }
  $("#deck-editor-name").value = ui.deckDraft.name;
  $("#deck-editor-religion").value = ui.deckDraft.religion;
  $("#deck-delete-button").disabled = !ui.deckDraft.id;
  $("#deck-copy").disabled = !ui.deckDraft.id;
  cleanDeck = JSON.stringify(deckPayload());
  $("#deck-feedback").textContent = "";
  renderDeckLibrary();
  renderDeckLists();
}

function renderDeckLibrary() {
  const list = $("#deck-saved-list");
  list.replaceChildren();
  const availableIds = new Set((ui.deckEditor?.decks || []).map(deck => deck.id));
  ui.deckSelection = new Set([...ui.deckSelection].filter(id => availableIds.has(id)));
  visibleDecks().forEach(deck => {
    const row = document.createElement("div");
    row.className = "deck-saved-entry-row";
    const selection = document.createElement("input");
    selection.type = "checkbox";
    selection.className = "deck-export-checkbox";
    selection.checked = ui.deckSelection.has(deck.id);
    selection.setAttribute("aria-label", `Seleziona ${deck.name}`);
    selection.addEventListener("change", () => {
      if (selection.checked) ui.deckSelection.add(deck.id);
      else ui.deckSelection.delete(deck.id);
      updateDeckSelectionControls();
    });
    const button = document.createElement("button");
    button.type = "button";
    button.className = `deck-saved-entry${deck.id === ui.deckDraft?.id ? " active" : ""}`;
    button.setAttribute("role", "option");
    button.setAttribute("aria-selected", deck.id === ui.deckDraft?.id ? "true" : "false");
    const name = document.createElement("strong");
    name.textContent = deck.name;
    button.append(deckFaithIcon(deck.religion), name);
    button.addEventListener("click", () => { if (confirmDiscard()) loadDeckDraft(deck); });
    row.append(selection, button);
    list.append(row);
  });
  updateDeckSelectionControls();
}

function visibleDecks() {
  const query = $("#find-deck").value.trim().toLocaleLowerCase("it");
  return (ui.deckEditor?.decks || []).filter(deck =>
    `${deck.name} ${deck.religion}`.toLocaleLowerCase("it").includes(query));
}

function updateDeckSelectionControls() {
  const count = ui.deckSelection.size;
  const visible = visibleDecks();
  const checked = visible.filter(deck => ui.deckSelection.has(deck.id)).length;
  $("#delete-selected").disabled = !count;
  $("#delete-selected").textContent = `Elimina selezionati (${count})`;
  $("#deck-export-button").disabled = !count && !ui.deckDraft?.id;
  $("#deck-export-button").textContent = count ? `Esporta (${count})` : "Esporta";
  $("#deck-select-all").disabled = !visible.length;
  $("#deck-select-all").checked = checked > 0 && checked === visible.length;
  $("#deck-select-all").indeterminate = checked > 0 && checked < visible.length;
  $(".deck-select-all span").textContent = $("#find-deck").value.trim() ? "Seleziona visibili" : "Seleziona tutti";
}

function showDeckCardInfo(card) {
  const info = $("#deck-card-info");
  info.replaceChildren();
  const label = document.createElement("small");
  label.innerHTML = cardRank(card);
  label.append((label.childElementCount ? " · " : "") + (card.expansion || "Neutre"));
  const name = document.createElement("strong");
  name.textContent = card.name;
  const effect = document.createElement("p");
  const stats = [];
  if (card.strength != null) stats.push(`Forza ${card.strength}`);
  if (card.faith != null) stats.push(`Fede ${card.faith}`);
  effect.textContent = [stats.join(" · "), card.effect_text || "Nessun testo effetto."].filter(Boolean).join(" — ");
  info.append(label, name, effect);
  info.scrollTop = 0;
}

function catalogueCardStats(card, quantity = null) {
  const rank = cardRank(card);
  const faith = card.faith ?? "–";
  const attack = card.strength ?? "–";
  const inspiration = card.faith ?? card.cost ?? "–";
  const copies = quantity == null ? `max ${card.max_copies}` : `${quantity} ${quantity === 1 ? "copia" : "copie"} · max ${card.max_copies}`;
  return `${rank}<span data-tip="Fede">◈ ${faith}</span><span data-tip="Attacco">✦ ${attack}</span><span data-tip="Ispirazione"><i class="inspiration-symbol" aria-hidden="true"></i> ${inspiration}</span><span>${copies}</span>`;
}

function adjustDeckCard(card, delta) {
  if (!ui.deckDraft) return;
  const current = ui.deckDraft.cards.get(card.name) || 0;
  const next = Math.max(0, Math.min(card.max_copies, current + delta));
  if (next) ui.deckDraft.cards.set(card.name, next);
  else ui.deckDraft.cards.delete(card.name);
  renderDeckLists();
}

function makeDeckCardRow(card, currentOnly = false) {
  const qty = ui.deckDraft.cards.get(card.name) || 0;
  const row = document.createElement("div");
  row.className = "deck-card-row";
  const main = document.createElement("button");
  main.type = "button";
  main.className = "deck-card-row-main";
  main.setAttribute("aria-controls", "deck-card-info");
  const title = document.createElement("strong");
  title.textContent = card.name;
  const meta = document.createElement("small");
  meta.className = "catalogue-card-stats";
  meta.innerHTML = catalogueCardStats(card);
  main.append(deckFaithIcon(card.expansion), title, meta);
  main.addEventListener("click", () => showDeckCardInfo(card));
  const actions = document.createElement("div");
  actions.className = "deck-row-actions";
  if (currentOnly) {
    const minus = document.createElement("button");
    minus.type = "button";
    minus.textContent = "−";
    minus.dataset.tip = "Rimuovi una copia";
    minus.addEventListener("click", () => adjustDeckCard(card, -1));
    actions.append(minus);
  }
  const count = document.createElement("span");
  count.className = "deck-qty";
  count.textContent = String(qty);
  const plus = document.createElement("button");
  plus.type = "button";
  plus.textContent = "+";
  plus.dataset.tip = "Aggiungi una copia";
  plus.disabled = qty >= card.max_copies;
  plus.addEventListener("click", () => adjustDeckCard(card, 1));
  actions.append(count, plus);
  row.append(main, actions);
  return row;
}

const deckStatFields = { crosses: "Croci", faith: "Fede", strength: "Forza" };
const deckRanges = new Map();

// The two special positions precede zero on the range controls.
function deckStatValue(card, field) {
  const value = card[field];
  if (value == null || value === "") return -2;
  return String(value).toLowerCase() === "white" ? -1 : Number(value);
}

function deckStatLabel(value) {
  return value === -2 ? "Assente" : value === -1 ? "Bianca" : String(value);
}

function setupDeckRanges(cards) {
  const container = $("#deck-stat-ranges");
  container.replaceChildren();
  deckRanges.clear();
  for (const [field, title] of Object.entries(deckStatFields)) {
    const values = [...new Set(cards.map(card => deckStatValue(card, field)))].sort((a,b) => a-b);
    if (values.length < 2) continue;
    const last = values.length - 1;
    const row = document.createElement("div");
    row.innerHTML = `<div>${title}<output></output></div><div class="deck-range">
      <input type="range" min="0" max="${last}" value="0" aria-label="${title}, minimo">
      <input type="range" min="0" max="${last}" value="${last}" aria-label="${title}, massimo">
    </div>`;
    const track = row.querySelector(".deck-range");
    const [low, high] = track.querySelectorAll("input");
    const range = { values, low, high, last };
    deckRanges.set(field, range);
    function update(handle) {
      if (+low.value > +high.value) handle.value = handle === low ? high.value : low.value;
      range.min = values[low.value];
      range.max = values[high.value];
      range.active = +low.value !== 0 || +high.value !== last;
      const a = deckStatLabel(range.min), b = deckStatLabel(range.max);
      low.setAttribute("aria-valuetext", a);
      high.setAttribute("aria-valuetext", b);
      const special = values.slice(+low.value, +high.value + 1).filter(v => v < 0).map(deckStatLabel);
      const first = values.find(v => v >= Math.max(0, range.min));
      if (first <= range.max) special.push(first === range.max ? b : first + " – " + b);
      row.querySelector("output").textContent = range.active ? special.join(" · ") : "Tutti";
      track.style.setProperty("--start", 100 * low.value / last + "%");
      track.style.setProperty("--end", 100 * high.value / last + "%");
    }
    range.reset = () => { low.value = 0; high.value = last; update(); };
    track.addEventListener("input", event => { update(event.target); refreshDeckCatalogue(); });
    // Choose the closest handle, including when both occupy the same stop.
    let handle;
    function drag(event) {
      const rect = track.getBoundingClientRect();
      const position = (event.clientX - rect.left - 8) * last / (rect.width - 16);
      if (!handle) {
        if (+low.value === +high.value && Math.round(position) === +low.value) return;
        handle = position <= (+low.value + +high.value) / 2 ? low : high;
        handle.focus({preventScroll:true});
      }
      const next = Math.max(0, Math.min(last, Math.round(position)));
      if (next === +handle.value) return;
      handle.value = next;
      handle.dispatchEvent(new Event("input", { bubbles:true }));
    }
    track.addEventListener("pointerdown", event => {
      if (event.button !== 0) return;
      event.preventDefault();
      track.setPointerCapture(event.pointerId);
      handle = null;
      drag(event);
    });
    track.addEventListener("pointermove", event => {
      if (track.hasPointerCapture(event.pointerId)) drag(event);
    });
    update();
    container.append(row);
  }
  resetDeckStats();
}

function resetDeckStats() {
  $("#deck-stat-sort").value = "";
  for (const range of deckRanges.values()) range.reset();
  $("#deck-stat-toggle").textContent = "Statistiche";
}

function refreshDeckCatalogue() {
  const active = [...deckRanges.values()].filter(range => range.active).length;
  const sort = $("#deck-stat-sort");
  const label = sort.value ? sort.selectedOptions[0].textContent : "Statistiche";
  $("#deck-stat-toggle").textContent = active ? `${label} · ${active}` : label;
  $("#deck-catalogue-list").scrollTop = 0;
  renderDeckCatalogue();
}

$("#deck-stat-sort").addEventListener("change", refreshDeckCatalogue);
$("#deck-stat-reset").addEventListener("click", () => { resetDeckStats(); refreshDeckCatalogue(); });

$("#reset-filters").addEventListener("click", () => {
  $("#deck-search").value = "";
  $("#deck-type-filter").value = "";
  $("#deck-expansion-filter").value = "";
  resetDeckStats();
  refreshDeckCatalogue();
  $("#deck-search").focus();
});

function filteredDeckCatalogue() {
  const search = $("#deck-search").value.trim().toLocaleLowerCase("it");
  const type = $("#deck-type-filter").value;
  const expansion = $("#deck-expansion-filter").value;
  const ranges = [...deckRanges].filter(([, range]) => range.active);
  const cards = (ui.deckEditor?.cards || []).filter(card =>
    (!search || card.name.toLocaleLowerCase("it").includes(search) || (card.effect_text || "").toLocaleLowerCase("it").includes(search)) &&
    (!type || card.card_type === type) && (!expansion || card.expansion === expansion) &&
    ranges.every(([field, range]) => {
      const value = deckStatValue(card, field);
      return value >= range.min && value <= range.max;
    })
  );
  const [field, direction] = $("#deck-stat-sort").value.split(":");
  if (field) cards.sort((a,b) => {
    const x = deckStatValue(a, field), y = deckStatValue(b, field);
    if (x < 0 || y < 0) return (y < 0) - (x < 0) || y - x;
    return (x - y) * Number(direction);
  });
  return cards;
}

function deckPayload() {
  return {
    id: ui.deckDraft.id,
    name: $("#deck-editor-name").value.trim(),
    religion: $("#deck-editor-religion").value,
    cards: [...ui.deckDraft.cards].map(([name, qty]) => ({ name, qty }))
  };
}

async function validateDeckDraft() {
  if (!ui.deckDraft) return;
  try {
    const report = await api("/api/deck-editor/validate", { cards: deckPayload().cards });
    const validity = $("#deck-validity");
    validity.textContent = report.valid ? "Deck valido" : "Da completare";
    validity.classList.toggle("valid", report.valid);
    const rules = $("#deck-rules");
    const messages = report.errors.length ? report.errors : ["Regolamento: OK"];
    if (report.notes.length) messages.push(...report.notes);
    rules.textContent = messages.join("\n");
    rules.classList.toggle("has-errors", report.errors.length > 0);
  } catch (error) {
    $("#deck-rules").textContent = error.message;
  }
}

function renderDeckCatalogue() {
  const catalogue = filteredDeckCatalogue();
  $("#deck-catalogue-count").textContent = `${catalogue.length} carte`;
  const catalogueList = $("#deck-catalogue-list");
  catalogueList.replaceChildren(...catalogue.map(card => makeDeckCardRow(card)));
  if (!catalogue.length) {
    const empty = document.createElement("div"); empty.className = "deck-empty"; empty.textContent = "Nessuna carta corrisponde ai filtri."; catalogueList.append(empty);
  }
}

function renderDeckLists() {
  if (!ui.deckDraft) return;
  const cardsByName = new Map((ui.deckEditor.cards || []).map(card => [card.name, card]));
  renderDeckCatalogue();
  const selected = [...ui.deckDraft.cards.entries()].filter(([, qty]) => qty > 0).map(([name]) => cardsByName.get(name)).filter(Boolean);
  selected.sort((a, b) => a.name.localeCompare(b.name, "it"));
  renderDeckStats(selected);
  const currentList = $("#deck-current-list");
  currentList.replaceChildren(...selected.map(card => makeDeckCardRow(card, true)));
  if (!selected.length) {
    const empty = document.createElement("div"); empty.className = "deck-empty"; empty.textContent = "Aggiungi carte dal catalogo."; currentList.append(empty);
  }
  const total = [...ui.deckDraft.cards.values()].reduce((sum, qty) => sum + qty, 0);
  $("#deck-progress").value = total;
  $("#deck-total").textContent = `${total} carte (min. 45)`;
  clearTimeout(ui.deckValidationTimer);
  ui.deckValidationTimer = setTimeout(validateDeckDraft, 100);
}

function populateDeckEditorFilters() {
  setupDeckRanges(ui.deckEditor.cards);
  const data = ui.deckEditor;
  const religion = $("#deck-editor-religion");
  religion.replaceChildren(...data.religions.map(value => new Option(value, value)));
  const types = [...new Set(data.cards.map(card => card.card_type))].sort((a, b) => a.localeCompare(b, "it"));
  $("#deck-type-filter").replaceChildren(new Option("Tutti i tipi", ""), ...types.map(value => new Option(value, value)));
  const expansions = [...new Set(data.cards.map(card => card.expansion).filter(Boolean))].sort((a, b) => a.localeCompare(b, "it"));
  $("#deck-expansion-filter").replaceChildren(new Option("Tutte le espansioni", ""), ...expansions.map(value => new Option(value, value)));
}

async function openDeckEditor(returnDialog) {
  ui.deckEditorReturn = returnDialog || null;
  returnDialog?.close();
  try {
    ui.deckEditor = await api("/api/deck-editor");
    ui.deckSelection = new Set();
    populateDeckEditorFilters();
    $("#find-deck").value = "";
    $("#deck-search").value = "";
    loadDeckDraft();
    $("#deck-editor-dialog").showModal();
  } catch (error) {
    setMessage(error.message, true);
    ui.deckEditorReturn?.showModal();
  }
}

$("#setup-deck-editor-button").addEventListener("click", () => openDeckEditor($("#setup-dialog")));
$("#pause-deck-editor-button").addEventListener("click", () => openDeckEditor($("#pause-dialog")));
$("#deck-new-button").addEventListener("click", () => { if (confirmDiscard()) loadDeckDraft(); });
$("#deck-select-all").addEventListener("change", event => {
  for (const deck of visibleDecks()) {
    if (event.target.checked) ui.deckSelection.add(deck.id);
    else ui.deckSelection.delete(deck.id);
  }
  renderDeckLibrary();
});
$("#deck-import-button").addEventListener("click", () => $("#deck-import-input").click());
$("#deck-import-input").addEventListener("change", async event => {
  const files = [...event.target.files];
  event.target.value = "";
  if (!files.length) return;
  const button = $("#deck-import-button");
  button.disabled = true;
  try {
    const documents = [];
    const parseErrors = [];
    for (const file of files) {
      try {
        documents.push(JSON.parse(await file.text()));
      } catch (_) {
        parseErrors.push(`${file.name}: il file non contiene JSON valido.`);
      }
    }
    if (!documents.length) throw new Error(parseErrors.join(" | "));
    if (!confirmDiscard() || !confirm(`Importare ${documents.length} file? I mazzi presenti non saranno sovrascritti.`)) return;
    const result = await api("/api/deck-editor/import", { documents });
    $("#find-deck").value = "";
    ui.deckEditor = result.editor;
    ui.config = result.config;
    ui.deckSelection = new Set((result.report.imported || []).map(deck => deck.id));
    refreshDeckSelects(result.config);
    populateDeckEditorFilters();
    const lastImported = (result.report.imported || []).at(-1);
    if (lastImported) loadDeckDraft(result.editor.decks.find(deck => deck.id === lastImported.id));
    const importErrors = [...(result.report.errors || []), ...parseErrors];
    const details = importErrors.length ? ` ${importErrors.join(" | ")}` : "";
    setMessage(result.message + details, importErrors.length > 0);
  } catch (error) {
    setMessage(error.message, true);
  } finally {
    button.disabled = false;
  }
});
$("#deck-export-button").addEventListener("click", async () => {
  const button = $("#deck-export-button");
  button.disabled = true;
  try {
    const ids = ui.deckSelection.size ? [...ui.deckSelection] : [ui.deckDraft.id];
    if (ids.includes(ui.deckDraft.id) && cleanDeck !== JSON.stringify(deckPayload()) &&
        !confirm("Esportare la versione salvata senza includere le modifiche in corso?")) return;
    const result = await api("/api/deck-editor/export", { deck_ids: ids });
    const content = JSON.stringify(result.document, null, 2);
    if (window.pywebview?.api?.save_deck_export) {
      const saved = await window.pywebview.api.save_deck_export(content, result.filename);
      if (saved?.cancelled) return;
      if (!saved?.ok) throw new Error(saved?.message || "Esportazione non riuscita.");
      setMessage(`Deck esportati in ${saved.path}`);
    } else {
      const blob = new Blob([content], { type: "application/json;charset=utf-8" });
      const link = document.createElement("a");
      const downloadUrl = URL.createObjectURL(blob);
      link.href = downloadUrl;
      link.download = result.filename;
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
      setMessage("Esportazione deck completata.");
    }
  } catch (error) {
    setMessage(error.message, true);
  } finally {
    updateDeckSelectionControls();
  }
});
$("#deck-search").addEventListener("input", refreshDeckCatalogue);
$("#deck-type-filter").addEventListener("change", refreshDeckCatalogue);
$("#deck-expansion-filter").addEventListener("change", refreshDeckCatalogue);
$("#deck-editor-name").addEventListener("input", () => { if (ui.deckDraft) ui.deckDraft.name = $("#deck-editor-name").value; });
$("#deck-editor-religion").addEventListener("change", () => { if (ui.deckDraft) ui.deckDraft.religion = $("#deck-editor-religion").value; });
$("#deck-save-button").onclick = () => saveDraft(false);
$("#deck-copy").onclick = () => saveDraft(true);
async function saveDraft(copy) {
  const button = $("#deck-save-button");
  button.disabled = true;
  try {
    $("#deck-copy").disabled = true;
    const payload = deckPayload();
    if (copy) {
      payload.id = null;
      payload.name = (payload.name.slice(0, 40) + " (copia)").trim();
    }
    const result = await api("/api/deck-editor/save", payload);
    $("#find-deck").value = "";
    ui.deckEditor = result.editor;
    ui.config = result.config;
    if (!result.config.decks.some(deck => deck.id === ui.options?.default_deck)) {
      ui.options.default_deck = result.config.defaults.player_deck;
    }
    refreshDeckSelects(result.config);
    populateDeckEditorFilters();
    loadDeckDraft(result.editor.decks.find(deck => deck.id === result.deck.id));
    setMessage(result.message);
  } catch (error) {
    setMessage(error.message, true);
    $("#deck-rules").textContent = error.message;
    $("#deck-rules").classList.add("has-errors");
  } finally {
    button.disabled = false;
    $("#deck-copy").disabled = !ui.deckDraft.id;
  }
}
const deleteDialog = $("#delete-decks-dialog");
function askDeleteDecks(ids) {
  const decks = ui.deckEditor.decks.filter(deck=>ids.has(deck.id));
  if (!decks.length) return;
  const deletingDraft = ids.has(ui.deckDraft.id);
  $("#delete-decks-title").textContent = decks.length === 1 ? "Eliminare questo mazzo?" : `Eliminare ${decks.length} mazzi?`;
  deleteDialog.querySelector("ul").replaceChildren(...decks.map(deck=>{
    const row = document.createElement("li");
    row.textContent = deck.name + " · " + deck.religion;
    return row;
  }));
  $("#delete-draft-warning").hidden = !deletingDraft || cleanDeck === JSON.stringify(deckPayload());
  $("#delete-error").textContent = "";
  const confirm = $("#confirm-delete-decks");
  confirm.onclick = async () => {
    confirm.disabled = deleteDialog.querySelector("[data-close-dialog]").disabled = true;
    try {
      const result = await api("/api/deck-editor/delete", {deck_ids: decks.map(d=>d.id)});
      ui.deckEditor = result.editor;
      ui.config = result.config;
      if (!result.config.decks.some(deck=>deck.id === ui.options.default_deck))
        ui.options.default_deck = result.config.defaults.player_deck;
      refreshDeckSelects(result.config);
      if (deletingDraft) loadDeckDraft();
      else renderDeckLibrary();
      deleteDialog.close();
      $("#deck-feedback").textContent = result.message;
    } catch (error) {
      $("#delete-error").textContent = error.message;
    } finally {
      confirm.disabled = deleteDialog.querySelector("[data-close-dialog]").disabled = false;
    }
  };
  deleteDialog.showModal();
}
deleteDialog.oncancel = event => {
  if ($("#confirm-delete-decks").disabled) event.preventDefault();
};
$("#delete-selected").onclick = () => askDeleteDecks(ui.deckSelection);
$("#deck-delete-button").onclick = () => askDeleteDecks(new Set([ui.deckDraft.id]));
$("#deck-editor-dialog").addEventListener("close", () => {
  const returnDialog = ui.deckEditorReturn;
  ui.deckEditorReturn = null;
  if (returnDialog === $("#setup-dialog")) updateSetupMode();
  if (returnDialog && !$("dialog[open]")) returnDialog.showModal();
});

const testZoneDefinitions = [
  { key: "deck", label: "Reliquiario", collection: true, gridClass: "resource-zone" },
  { key: "hand", label: "Mano", collection: true, gridClass: "resource-zone" },
  { key: "graveyard", label: "Cimitero", collection: true, gridClass: "resource-zone" },
  { key: "excommunicated", label: "Scomunicate", collection: true, gridClass: "resource-zone" },
  { key: "attack", label: "Santi in attacco", slots: 3, types: ["santo", "token"], gridClass: "saint-zone" },
  { key: "defense", label: "Santi in difesa", slots: 3, types: ["santo", "token"], gridClass: "saint-zone" },
  { key: "artifacts", label: "Artefatti", slots: 4, types: ["artefatto"], gridClass: "artifact-zone" },
  { key: "building", label: "Edificio", slots: 1, types: ["edificio"], gridClass: "single-zone" },
  { key: "innate", label: "Carta Innata", slots: 1, types: ["innata"], gridClass: "single-zone" }
];

function emptyTestPlayer(name) {
  return {
    name, deck: [], hand: [], graveyard: [], excommunicated: [],
    attack: [null, null, null], defense: [null, null, null],
    artifacts: [null, null, null, null], building: [null], innate: [null], sin: 0
  };
}

function resetTestDraft() {
  ui.testDraft = { players: [emptyTestPlayer("Pellegrino"), emptyTestPlayer("Custode")] };
  ui.testStep = 0;
}

function testCurrentPlayerIndex() { return ui.testStep === 0 ? 1 : 0; }

function testCardByName(name) {
  return ui.testEditor?.cards.find(card => card.name === name) || null;
}

function testPlayerCounts(player) {
  const counts = new Map();
  [player.deck, player.hand, player.graveyard, player.excommunicated, player.attack, player.defense, player.artifacts, player.building, player.innate]
    .flat().filter(Boolean).forEach(name => counts.set(name, (counts.get(name) || 0) + 1));
  return counts;
}

function testZoneDescription(player, zone, slot = null) {
  const values = player[zone];
  if (slot != null) return values[slot] || "Slot vuoto";
  if (!values.length) return "Zona vuota";
  const counts = new Map();
  values.forEach(name => counts.set(name, (counts.get(name) || 0) + 1));
  return [...counts].map(([name, qty]) => `${qty}× ${name}`).join(", ");
}

function renderTestBoard() {
  const playerIndex = testCurrentPlayerIndex();
  const player = ui.testDraft.players[playerIndex];
  $("#test-game-title").textContent = playerIndex === 1 ? "Configura l'avversario" : "Configura il giocatore";
  const board = $("#test-zone-board");
  board.replaceChildren(...testZoneDefinitions.map(definition => {
    const group = document.createElement("section");
    group.className = `test-zone-group ${definition.gridClass || ""}`;
    const heading = document.createElement("h3");
    heading.textContent = definition.label;
    const slots = document.createElement("div");
    slots.className = "test-zone-slots";
    const count = definition.collection ? 1 : definition.slots;
    for (let slot = 0; slot < count; slot += 1) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "test-zone-button";
      const description = testZoneDescription(player, definition.key, definition.collection ? null : slot);
      const filled = definition.collection ? player[definition.key].length > 0 : Boolean(player[definition.key][slot]);
      button.classList.toggle("filled", filled);
      const title = document.createElement("strong");
      title.textContent = definition.collection ? `${player[definition.key].length} carte` : `${definition.label} ${slot + 1}`;
      const detail = document.createElement("small");
      detail.textContent = description;
      button.append(title, detail);
      const open = event => { event.preventDefault(); openTestPicker(playerIndex, definition, definition.collection ? null : slot); };
      button.addEventListener("click", open);
      button.addEventListener("contextmenu", open);
      slots.append(button);
    }
    group.append(heading, slots);
    return group;
  }));
}

function renderTestWizard() {
  $$('[data-test-step]').forEach(node => node.classList.toggle("active", Number(node.dataset.testStep) === ui.testStep));
  $("#test-zone-step").hidden = ui.testStep === 2;
  $("#test-start-step").hidden = ui.testStep !== 2;
  $("#test-back-button").disabled = ui.testStep === 0;
  $("#test-next-button").hidden = ui.testStep === 2;
  $("#test-start-button").hidden = ui.testStep !== 2;
  if (ui.testStep < 2) renderTestBoard();
  else {
    $("#test-game-title").textContent = "Scegli il primo turno";
    const summaries = ui.testDraft.players.map((player, index) => {
      const field = [...player.attack, ...player.defense, ...player.artifacts, ...player.building].filter(Boolean).length;
      const innate = player.innate.filter(Boolean).length;
      return `${index === 0 ? "Giocatore" : "Avversario"}: ${player.deck.length} deck, ${player.hand.length} mano, ${player.graveyard.length} cimitero, ${player.excommunicated.length} scomunicate, ${field} terreno, ${innate} Innata.`;
    });
    $("#test-scenario-summary").textContent = summaries.join(" ");
  }
}

function showTestPickerPreview(card) {
  const preview = $("#test-picker-preview");
  preview.replaceChildren();
  const type = document.createElement("small");
  type.innerHTML = cardRank(card);
  type.append((type.childElementCount ? " · " : "") + (card.expansion || "Neutre"));
  const name = document.createElement("strong");
  name.textContent = card.name;
  const effect = document.createElement("p");
  effect.textContent = `${card.strength != null ? `ATK ${card.strength} · Fede ${card.faith ?? "–"} · ` : ""}${card.effect_text || "Nessun testo effetto."}`;
  preview.append(type, name, effect);
}

function testPickerCards() {
  const definition = ui.testPicker.definition;
  const search = $("#test-card-search").value.trim().toLocaleLowerCase("it");
  const type = $("#test-card-type").value;
  const expansion = $("#test-card-expansion").value;
  return ui.testEditor.cards.filter(card => {
    const cardType = card.card_type.toLocaleLowerCase("it");
    return (!definition.types || definition.types.includes(cardType)) &&
      (!type || card.card_type === type) && (!expansion || card.expansion === expansion) &&
      (!search || card.name.toLocaleLowerCase("it").includes(search) || (card.effect_text || "").toLocaleLowerCase("it").includes(search));
  });
}

function adjustTestZone(card, delta) {
  const { playerIndex, definition, slot } = ui.testPicker;
  const player = ui.testDraft.players[playerIndex];
  if (definition.collection) {
    if (delta > 0) {
      const used = testPlayerCounts(player).get(card.name) || 0;
      if (used >= card.max_copies) { setMessage(`${card.name}: massimo ${card.max_copies} copie.`, true); return; }
      player[definition.key].push(card.name);
    } else {
      const index = player[definition.key].lastIndexOf(card.name);
      if (index >= 0) player[definition.key].splice(index, 1);
    }
  } else if (delta > 0) {
    const old = player[definition.key][slot];
    const used = (testPlayerCounts(player).get(card.name) || 0) - (old === card.name ? 1 : 0);
    if (used >= card.max_copies) { setMessage(`${card.name}: massimo ${card.max_copies} copie.`, true); return; }
    player[definition.key][slot] = card.name;
  } else {
    player[definition.key][slot] = null;
  }
  renderTestPicker();
}

function testCardRow(card) {
  const row = document.createElement("div");
  row.className = "deck-card-row test-card-add-row";
  row.tabIndex = 0;
  row.setAttribute("role", "button");
  row.setAttribute("aria-label", `Aggiungi ${card.name} alla zona`);
  const main = document.createElement("div");
  main.className = "deck-card-row-main";
  const title = document.createElement("strong"); title.textContent = card.name;
  const meta = document.createElement("small"); meta.className = "catalogue-card-stats"; meta.innerHTML = catalogueCardStats(card);
  main.append(title, meta);
  main.addEventListener("mouseenter", () => showTestPickerPreview(card));
  row.addEventListener("focus", () => showTestPickerPreview(card));
  row.addEventListener("click", () => adjustTestZone(card, 1));
  row.addEventListener("keydown", event => {
    if (event.key !== "Enter" && event.key !== " ") return;
    event.preventDefault();
    adjustTestZone(card, 1);
  });
  row.append(main);
  return row;
}

function renderTestPickerSelection() {
  const { playerIndex, definition, slot } = ui.testPicker;
  const player = ui.testDraft.players[playerIndex];
  const names = definition.collection ? player[definition.key] : [player[definition.key][slot]].filter(Boolean);
  const counts = new Map(); names.forEach(name => counts.set(name, (counts.get(name) || 0) + 1));
  const list = $("#test-zone-selection");
  list.replaceChildren(...[...counts].map(([name, qty]) => {
    const card = testCardByName(name);
    const row = document.createElement("div"); row.className = "deck-card-row";
    const main = document.createElement("div"); main.className = "deck-card-row-main";
    const title = document.createElement("strong"); title.textContent = name;
    const meta = document.createElement("small"); meta.className = "catalogue-card-stats";
    meta.innerHTML = card ? catalogueCardStats(card, qty) : `${qty} ${qty === 1 ? "copia" : "copie"}`;
    main.append(title, meta);
    main.addEventListener("mouseenter", () => card && showTestPickerPreview(card));
    const actions = document.createElement("div"); actions.className = "deck-row-actions";
    const remove = document.createElement("button"); remove.type = "button"; remove.textContent = "−"; remove.addEventListener("click", () => adjustTestZone(card, -1));
    actions.append(remove); row.append(main, actions); return row;
  }));
  if (!names.length) { const empty = document.createElement("div"); empty.className = "deck-empty"; empty.textContent = "Zona vuota."; list.append(empty); }
}

function renderTestPicker() {
  const results = $("#test-card-results");
  const cards = testPickerCards();
  results.replaceChildren(...cards.map(testCardRow));
  if (!cards.length) { const empty = document.createElement("div"); empty.className = "deck-empty"; empty.textContent = "Nessuna carta disponibile con questi filtri."; results.append(empty); }
  renderTestPickerSelection();
}

function openTestPicker(playerIndex, definition, slot) {
  ui.testPicker = { playerIndex, definition, slot };
  $("#test-picker-side").textContent = playerIndex === 1 ? "AVVERSARIO" : "GIOCATORE";
  $("#test-picker-title").textContent = slot == null ? definition.label : `${definition.label} ${slot + 1}`;
  $("#test-card-search").value = "";
  $("#test-card-type").value = "";
  $("#test-card-expansion").value = "";
  renderTestPicker();
  $("#test-card-picker-dialog").showModal();
}

async function openTestGame() {
  $("#setup-dialog").close();
  $("#main-menu-dialog").close();
  ui.testStarted = false;
  try {
    ui.testEditor = await api("/api/test-editor");
    resetTestDraft();
    const types = [...new Set(ui.testEditor.cards.map(card => card.card_type))].sort((a, b) => a.localeCompare(b, "it"));
    const expansions = [...new Set(ui.testEditor.cards.map(card => card.expansion).filter(Boolean))].sort((a, b) => a.localeCompare(b, "it"));
    $("#test-card-type").replaceChildren(new Option("Tutti i tipi", ""), ...types.map(value => new Option(value, value)));
    $("#test-card-expansion").replaceChildren(new Option("Tutte le espansioni", ""), ...expansions.map(value => new Option(value, value)));
    renderTestWizard();
    $("#test-game-dialog").showModal();
  } catch (error) { setMessage(error.message, true); $("#main-menu-dialog").showModal(); }
}

$("#setup-test-game-button").addEventListener("click", openTestGame);
$("#test-card-search").addEventListener("input", renderTestPicker);
$("#test-card-type").addEventListener("change", renderTestPicker);
$("#test-card-expansion").addEventListener("change", renderTestPicker);
$("#test-picker-close").addEventListener("click", () => $("#test-card-picker-dialog").close());
$("#test-picker-continue").addEventListener("click", () => { $("#test-card-picker-dialog").close(); renderTestBoard(); });
$("#test-next-button").addEventListener("click", () => { ui.testStep = Math.min(2, ui.testStep + 1); renderTestWizard(); });
$("#test-back-button").addEventListener("click", () => { ui.testStep = Math.max(0, ui.testStep - 1); renderTestWizard(); });
$("#test-start-button").addEventListener("click", async () => {
  const button = $("#test-start-button"); button.disabled = true;
  try {
    const active = Number($('input[name="test-active-player"]:checked').value);
    const data = await api("/api/test-game", {
      mode: $("#test-game-mode").value,
      active_player: active,
      initial_draw: $("#test-initial-draw").checked,
      players: ui.testDraft.players
    });
    ui.selectedUid = null;
    showGameScreen();
    matchArchive.stop();
    render(data);
    ui.testStarted = true;
    $("#test-game-dialog").close();
    setMessage(data.message);
  } catch (error) { setMessage(error.message, true); }
  finally { button.disabled = false; }
});
$("#test-game-dialog").addEventListener("close", () => {
  if (!ui.testStarted && !$("dialog[open]")) $("#main-menu-dialog").showModal();
});

function updateSetupMode(reset = false) {
  const mode = $("#game-mode").value;
  const versusAi = mode === "ai";
  $("#opponent-name").disabled = versusAi;
  $("#opponent-name").value = versusAi ? "Custode" : ($("#opponent-name").value === "Custode" ? "Giocatore 2" : $("#opponent-name").value);
  $("#opponent-name-label").textContent = versusAi ? "Nome CPU" : "Nome giocatore 2";
  $("#opponent-setup").hidden = false;
  $("#online-setup").hidden = true;
  $("#start-game-button").hidden = false;
  staging.prepare(versusAi, reset);
}

function onlineProfile() {
  return {
    ...profiles.current(),
    player_name: ui.options?.username || $("#player-name").value,
    player_deck: preferredDeckId() || $("#player-deck").value,
    chain_auto: Boolean(ui.options?.chain_auto), chain_enabled: ui.options?.chain_enabled !== false
  };
}

function openMainMenu() {
  $("#coaching").hidden = true;
  matchArchive.stop();
  clearTimeout(ui.onlineTimer);
  hideGameScreen();
  if (!$("dialog[open]")) $("#main-menu-dialog").showModal();
}

function renderRoom(status) {
  ui.rematchAvailable = Boolean(status.rematch_required && status.rematch_vote == null);
  if (!ui.rematchAvailable) $("#rematch-dialog").close();
  if (ui.state?.mode === "online" && ui.state.winner != null) updateMatchMenu();
  ui.lobbyId=status.lobby_id;
  const previousPhase = ui.onlinePhase;
  if (previousPhase !== status.phase) $("#room-error").textContent = "";
  if (status.phase === "waiting" && previousPhase !== "waiting") {
    $("#deck-picker").close();
    if (previousPhase === "playing" || previousPhase === "rematch") {
      for (const id of ["player-details","result-dialog","rematch-dialog","coin-toss-dialog","pause-dialog","surrender-dialog"]) $("#"+id).close();
      hideGameScreen();
      matchArchive.stop();
      ui.onlineStateKey = null;
    }
  }
  ui.onlinePhase = status.phase;
  $("#online-room-title").textContent = status.room_name || "Stanza Holy War";
  $("#room-status").textContent = status.message || "";
  const participants = status.participants || [];
  const named = role => participants.find(player => player.role === role);
  const p1 = named("player1");
  const p2 = named("player2");
  const spectators = participants.filter(player => player.role === "spectator");

  $("#role-spectator").textContent = `${spectators.length} / 5${spectators.length ? ` · ${spectators.map(p => p.name).join(", ")}` : ""}`;
  $$('[data-room-role]').forEach(button => button.classList.toggle("selected", button.dataset.roomRole === status.player_role));
  const choosingDeck = status.phase === "deck_select" && ["player1", "player2"].includes(status.player_role);
  $("#online-deck-choice").hidden = !choosingDeck;
  if (choosingDeck && previousPhase !== "deck_select") {
    $("#online-player-deck").value = preferredDeckId() || ui.config.defaults.player_deck;
  }
  $("#proceed-room").hidden = !(status.is_host && status.phase === "waiting");
  const playersReady = [p1, p2].every(player => player?.ready);
  $("#start-online-match").hidden = !(status.is_host && status.phase === "deck_select");
  $("#start-online-match").disabled = !playersReady;
  staging.lobby(status,previousPhase);
  if (!status.playing && status.connected && !$("#online-room-dialog").open) {
    $("#online-browser-dialog").close();
    $("#online-room-dialog").showModal();
  }
}

let roomGeneration = 0;
async function pollOnline() {
  const generation = roomGeneration;
  clearTimeout(ui.onlineTimer);
  if (ui.onlineBusy) {
    ui.onlineTimer = setTimeout(pollOnline, 500);
    return;
  }
  ui.onlineBusy = true;
  try {
    const status = await api("/api/multiplayer/status");
    if (generation !== roomGeneration) return;
    if (["rejected","return_browser","error"].includes(status.phase)) {
      const message = status.message;
      if ($("#rematch-dialog").open) $("#rematch-dialog").close();
      if ($("#surrender-dialog").open) $("#surrender-dialog").close();
      await api("/api/multiplayer/leave", {});
      roomGeneration++;
      ui.onlinePhase = ui.onlineStateKey = null;
      hideGameScreen();
      for (const id of ["player-details","deck-picker","pause-dialog","coin-toss-dialog","result-dialog"]) $("#"+id).close();
      if ($("#online-room-dialog").open) $("#online-room-dialog").close();
      if (!$("#online-browser-dialog").open) $("#online-browser-dialog").showModal();
      await refreshRooms();
      $("#browser-status").textContent = message;
      return;
    }
    renderRoom(status);
    if (status.playing) {
      $("#deck-picker").close();
      if ($("#online-room-dialog").open) $("#online-room-dialog").close();
      const stateBeforePoll = ui.state;
      const data = await api("/api/state");
      if (generation !== roomGeneration) return;
      const key = JSON.stringify(data.game);
      // An action response may have already rendered a newer state during the fetch.
      if (ui.state === stateBeforePoll && key !== ui.onlineStateKey) {
        if (!ui.onlineStateKey || (ui.state?.winner != null && data.game?.winner == null)) matchArchive.start();
        showGameScreen();
        render(data, key);
      }
    }
    if (status.connected) ui.onlineTimer = setTimeout(pollOnline, status.playing ? 120 : 650);
  } catch (error) {
    if (generation !== roomGeneration) return;
    $("#online-status").textContent = error.message;
    ui.onlineTimer = setTimeout(pollOnline, 1500);
  } finally {
    ui.onlineBusy = false;
  }
}

async function refreshRooms() {
  clearTimeout(ui.browserTimer);
  if (!$("#online-browser-dialog").open || ui.browserBusy) return;
  ui.browserBusy = true;
  if (!$("#room-list").childElementCount) $("#browser-status").textContent = "Ricerca delle stanze...";
  try {
    const data = await api("/api/multiplayer/find", onlineProfile());
    staging.rooms(data.rooms || []);
  } catch (error) {
    $("#browser-status").textContent = error.message;
  } finally {
    ui.browserBusy = false;
    if ($("#online-browser-dialog").open) ui.browserTimer = setTimeout(refreshRooms, 5000);
  }
}

async function joinSelectedRoom(password = "") {
  const room = ui.joinTarget;
  if (!room || ui.joining || ui.hosting) return;
  ui.joining=true;
  try {
    const status = await api("/api/multiplayer/join", { ...onlineProfile(), ...await profiles.onlineCollection(), lobby_id: room.lobbyId, room_name: room.roomName, password_protected: room.passwordProtected, password });
    if ($("#join-password-dialog").open) $("#join-password-dialog").close();
    renderRoom(status); pollOnline();
  } catch (error) {
    if ($("#join-password-dialog").open) $("#join-error").textContent = error.message;
    else {
      $("#browser-status").textContent = error.message;
      ui.browserTimer = setTimeout(refreshRooms, 5000);
    }
  } finally { ui.joining=false; }
}

function beginJoinRoom(room) {
  if(ui.joining) return;
  clearTimeout(ui.browserTimer);
  ui.joinTarget = room;
  if (room.passwordProtected) {
    $("#protected-title").textContent = room.roomName;
    $("#join-error").textContent = "";
    $("#join-room-password").value = "";
    $("#join-password-dialog").showModal();
  }
  else joinSelectedRoom();
}

async function leaveOnlineRoom() {
  if ($("#leave-room").disabled) return;
  $("#leave-room").disabled = true;
  roomGeneration++;
  clearTimeout(ui.onlineTimer);
  try {
    await api("/api/multiplayer/leave", {});
  } catch (error) {
    $("#room-guidance").textContent = error.message;
    pollOnline();
    return;
  } finally {
    $("#leave-room").disabled = false;
  }
  hideGameScreen();
  $("#deck-picker").close();
  ui.onlineStateKey = null;
  ui.onlinePhase = null;
  if ($("#online-room-dialog").open) $("#online-room-dialog").close();
  if (!$("#online-browser-dialog").open) $("#online-browser-dialog").showModal();
  refreshRooms();
}

$("#refresh-rooms").addEventListener("click", refreshRooms);
$("#open-host-room").addEventListener("click", () => { $("#host-error").textContent = ""; $("#room-name").value = `${ui.options.username} - Holy War`; $("#room-password").value = ""; $("#host-room-dialog").showModal(); });
$("#cancel-host-room").addEventListener("click", () => $("#host-room-dialog").close());
$("#host-room-form").addEventListener("submit", async event => {
  event.preventDefault();
  if(ui.hosting || ui.joining) return;
  ui.hosting=true;
  clearTimeout(ui.browserTimer);
  try {
    const status = await api("/api/multiplayer/host", { ...onlineProfile(), ...await profiles.onlineCollection(), room_name: $("#room-name").value, password: $("#room-password").value });
    $("#host-room-dialog").close(); renderRoom(status); pollOnline();
  } catch (error) {
    $("#host-error").textContent = error.message;
    ui.browserTimer = setTimeout(refreshRooms, 5000);
  } finally { ui.hosting=false; }
});
$("#join-password-form").addEventListener("submit", event => { event.preventDefault(); joinSelectedRoom($("#join-room-password").value); });
$("#cancel-join-room").addEventListener("click", () => $("#join-password-dialog").close());
$("#join-password-dialog").addEventListener("close", () => {
  if ($("#online-browser-dialog").open) refreshRooms();
});
async function performRoomAction(payload) {
  const generation = roomGeneration;
  $("#room-error").textContent = "";
  try {
    await api("/api/multiplayer/room-action", payload);
    if(payload.action==="select_deck") ui.onlineDeck=ui.config.decks.find(d=>d.id===payload.deck);
    const status = await api("/api/multiplayer/status");
    if (generation === roomGeneration) renderRoom(status);
  } catch (error) {
    if (generation === roomGeneration) $("#room-error").textContent = error.message;
  }
}
$$('[data-room-role]').forEach(button => button.addEventListener("click", () => performRoomAction({ action: "select_role", role: button.dataset.roomRole })));
$("#proceed-room").addEventListener("click", () => performRoomAction({ action: "proceed" }));
$("#confirm-online-deck").addEventListener("click", () => performRoomAction({ action: "select_deck", deck: $("#online-player-deck").value }));
$("#start-online-match").addEventListener("click", () => performRoomAction({ action: "start" }));
$("#leave-room").addEventListener("click", leaveOnlineRoom);

$("#game-mode").addEventListener("change", () => updateSetupMode(true));
$("#setup-back-menu").addEventListener("click", () => { $("#setup-dialog").close(); openMainMenu(); });
$("#setup-form").addEventListener("submit", async event => {
  event.preventDefault();
  if ($("#game-mode").value === "online") return;
  const submit = $("#start-game-button");
  submit.disabled = true;
  menuMusic.fadeOut();
  try {
    const data = await api("/api/new-game", {
      mode: $("#game-mode").value,
      player_name: $("#player-name").value,
      opponent_name: $("#opponent-name").value,
      player_deck: $("#player-deck").value,
      ...staging.opponentSelection(),
      chain_auto: Boolean(ui.options?.chain_auto), chain_enabled: ui.options?.chain_enabled !== false
    });
    ui.selectedUid = null;
    showGameScreen();
    ui.state = null;
    matchArchive.start();
    render(data);
    $("#setup-dialog").close();
    setMessage(data.message);
  } catch (error) {
    setMessage(error.message, true);
  } finally {
    if ($("#setup-dialog").open) menuMusic.resume();
    submit.disabled = false;
  }
});


const pauseDialog = $("#pause-dialog");
const surrenderDialog = $("#surrender-dialog");
function isPlaying() {
  return Boolean(ui.state && !ui.state.spectator && ui.state.winner == null);
}
function canLeaveMatch() {
  return !isPlaying() || ui.state.mode === "ai";
}
function closeMatchMenus() {
  if (ui.optionsReturnTo === "match" && $("#options-dialog").open) closeOptions();
  pauseDialog.close();
  surrenderDialog.close();
  $("#rematch-dialog").close();
}
function updateMatchMenu() {
  const game = ui.state;
  const finished = game.winner != null;
  const online = game.mode === "online";
  const rematch = finished && online && !game.spectator && ui.rematchAvailable;
  $("#surrender-button").hidden = $("#pause-surrender-button").hidden = !isPlaying();
  $(".chain-setting").hidden = !isPlaying();
  $("#new-game-button").hidden = !canLeaveMatch();
  $("#pause-results").hidden = !finished;
  $("#pause-rematch").hidden = $("#result-rematch").hidden = !rematch;
  $("#pause-deck-editor-button").hidden = game.mode !== "ai" || finished;
  $("#pause-help-button").hidden = finished || online;
  $("#resume-button").textContent = finished || online ? "Vedi campo" : "Riprendi partita";
  $("#pause-dialog h2").textContent = finished ? "Partita conclusa" :
    game.spectator ? "Spettatore" : online ? "Partita online" : "Partita in pausa";
  $("#pause-dialog .pause-hint").textContent = finished ? "Premi ESC per rivedere il campo." :
    online ? "La partita prosegue mentre il menu è aperto." : "Premi ESC per tornare al duello.";
}
function openPause() {
  if (!ui.state || $(".app-shell").hidden) return;
  if (!$("#coaching").hidden && !$("dialog[open]")) return window.practiceMenu(ui.state);
  if ($('dialog[open]')) return;
  updateMatchMenu();
  pauseDialog.showModal();
}
$("#menu-button").addEventListener("click", openPause);
$("#resume-button").addEventListener("click", () => pauseDialog.close());
$("#pause-results").onclick = () => {
  if (ui.state?.winner == null) return;
  pauseDialog.close();
  showOutcome(ui.state);
  if (!$("#result-dialog").open) $("#result-dialog").showModal();
};
$("#pause-rematch").onclick = $("#result-rematch").onclick = () => {
  if (ui.rematchAvailable && ui.state?.winner != null) $("#rematch-dialog").showModal();
};
$("#pause-options").onclick = $("#practice-options").onclick = () => openOptions("match");

$("#pause-log-button").addEventListener("click", () => {
  pauseDialog.close();
  $(".inspector").classList.add("open");
  $("#match-log").focus();
});
function openBugReport() {
  window.open("https://forms.gle/c195nMKhR8WKRpP87", "_blank", "noopener,noreferrer");
}
$("#bug-report-button").addEventListener("click", openBugReport);
$("#menu-bug-report").addEventListener("click", openBugReport);
$("#online-browser-bug-report").addEventListener("click", openBugReport);
$("#surrender-button").onclick = $("#pause-surrender-button").onclick = () => {
  if (!isPlaying()) return;
  pauseDialog.close();
  surrenderDialog.showModal();
};
$("#confirm-surrender-button").onclick = () => {
  surrenderDialog.close();
  if (isPlaying()) sendAction({ type: "surrender" });
};

function openMatchSetup(mode) {
  $("#main-menu-dialog").close();
  $("#game-mode").value = mode;
  $("#player-name").value = ui.options.username;
  $("#player-deck").value = preferredDeckId();
  updateSetupMode(true);
  $("#setup-dialog").showModal();
}
$("#menu-single-player").addEventListener("click", () => openMatchSetup("ai"));
$("#menu-local-multiplayer").addEventListener("click", () => openMatchSetup("local"));
$("#menu-online-multiplayer").addEventListener("click", () => {
  $("#main-menu-dialog").close(); $("#online-browser-dialog").showModal(); refreshRooms();
});
$("#online-browser-back").addEventListener("click", () => {
  clearTimeout(ui.browserTimer);
  $("#online-browser-dialog").close();
  openMainMenu();
});
$("#menu-deck-editor").addEventListener("click", () => openDeckEditor($("#main-menu-dialog")));
$("#menu-test-field").addEventListener("click", openTestGame);
function openOptions(returnTo = "main") {
  const match = returnTo === "match";
  $("#option-default-deck").closest("label").hidden = match;
  $("#option-default-chain").closest("label").hidden = match;
  $("#pref-speed").closest("label").hidden = match && (ui.state?.mode !== "ai" || ui.state.winner != null);
  $("#options-form .scenery").hidden = match;
  $("#options-form h3").textContent = match ? "Audio e duello" : "Profilo e duello";
  for (const key of ["bgm", "sfx"]) {
    const slider = $("#" + key);
    slider.value = ui.options[key] ?? 50;
    slider.oninput = () => {
      $(`output[for="${key}"]`).value = slider.value + "%";
      if (key === "bgm") menuMusic.volume(slider.valueAsNumber);
    };
    slider.oninput();
  }
  ui.optionsReturnTo = returnTo;
  $("#display-mode-field").style.display = window.pywebview?.api?.set_fullscreen ? "" : "none";
  $("#option-display-mode").value = ui.options.fullscreen === false ? "windowed" : "fullscreen";
  if ($("#main-menu-dialog").open) $("#main-menu-dialog").close();
  if ($("#online-browser-dialog").open) $("#online-browser-dialog").close();
  $("#option-default-deck").value = preferredDeckId();
  $("#option-default-chain").value = ui.options.chain_enabled === false ? "off" : ui.options.chain_auto ? "auto" : "on";
  $("#options-dialog").showModal();
}
function closeOptions() {
  menuMusic.volume(ui.options.bgm ?? 50);
  applyAppearance(preferences);
  $("#options-dialog").close();
  if (ui.optionsReturnTo === "match") return;
  if (ui.optionsReturnTo === "online") {
    $("#online-browser-dialog").showModal();
    refreshRooms();
  } else {
    openMainMenu();
  }
}
$("#menu-options").addEventListener("click", () => openOptions("main"));
$("#online-browser-options").addEventListener("click", () => openOptions("online"));
$("#cancel-options").addEventListener("click", closeOptions);
$("#options-form").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    ui.options = await api("/api/options", {
      bgm: $("#bgm").valueAsNumber,
      sfx: $("#sfx").valueAsNumber,
      fullscreen: $("#option-display-mode").value === "fullscreen",
      username: ui.options.username,
      default_deck: $("#option-default-deck").value,
      chain_auto: $("#option-default-chain").value === "auto",
      chain_enabled: $("#option-default-chain").value !== "off"
    });
    await window.pywebview?.api?.set_fullscreen?.(ui.options.fullscreen);
    saveAppearance();
    setMessage(ui.options.message);
    closeOptions();
  } catch (error) { setMessage(error.message, true); }
});
$("#menu-close").addEventListener("click", () => $("#close-game-dialog").showModal());
$("#confirm-close-game").addEventListener("click", async () => {
  try { await window.pywebview?.api?.close(); } catch (_) { window.close(); }
});
async function voteRematch(accept) {
  $("#rematch-dialog").close();
  try { await api("/api/multiplayer/room-action", { action: "rematch", accept }); pollOnline(); }
  catch (error) { setMessage(error.message, true); }
}
$("#accept-rematch").addEventListener("click", () => voteRematch(true));
$("#decline-rematch").addEventListener("click", () => voteRematch(false));
$("#confirm-coin-toss").addEventListener("click", () => sendAction({ type: "confirm_coin_toss" }));
$("#coin-toss-dialog").addEventListener("cancel", event => event.preventDefault());
$("#online-browser-dialog").addEventListener("cancel", event => {
  event.preventDefault();
  $("#online-browser-back").click();
});
$("#online-room-dialog").addEventListener("cancel", event => {
  event.preventDefault();
  leaveOnlineRoom();
});
$("#setup-dialog").addEventListener("cancel", event => {
  event.preventDefault();
  $("#setup-back-menu").click();
});
$("#options-dialog").addEventListener("cancel", event => {
  event.preventDefault();
  $("#cancel-options").click();
});
$("#close-inspector").addEventListener("click", () => $(".inspector").classList.remove("open"));
$$('[data-close-dialog]').forEach(button => button.addEventListener("click", () => button.closest("dialog").close()));
document.addEventListener("keydown", event => {
  if (event.code === "Space" && !event.repeat && !$("dialog[open]") && !$(".app-shell").hidden &&
      !event.target.closest("button,input,textarea,select") && !$("#chain-pass-button").hidden && !ui.targeting) {
    event.preventDefault();
    $("#chain-pass-button").click();
    return;
  }
  if (event.key !== "Escape" || document.querySelector("canvas[aria-label='Holy War']")) return;
  if (ui.placement) { event.preventDefault(); clearInteractionState(); return; }
  if (ui.targeting) { event.preventDefault(); cancelTargeting(); return; }
  if (!$("#card-context-menu").hidden) { event.preventDefault(); $("#card-context-menu").hidden = true; return; }
  if (!$('dialog[open]')) { event.preventDefault(); openPause(); }
});

async function boot() {
  try {
    const [config, data, online, options] = await Promise.all([
      api("/api/config"), api("/api/state"), api("/api/multiplayer/status"), menuMusic.options
    ]);
    ui.config = config;
    ui.options = options;
    await profiles.restorePeakDate();
    if (!config.decks.some(deck => deck.id === ui.options.default_deck)) {
      ui.options.default_deck = config.defaults.player_deck;
    }
    refreshDeckSelects(config);
    $("#player-name").value = options.username;
    $("#player-deck").value = ui.options.default_deck;
    $("#online-player-deck").value = ui.options.default_deck;
    $("#option-default-deck").value = ui.options.default_deck;
    $("#option-default-chain").value = options.chain_enabled === false ? "off" : options.chain_auto ? "auto" : "on";
    updateSetupMode();
    if (data.game) {
      render(data);
    } else {
      hideGameScreen();
    }
    await window.splashDone;
    if (online.connected) { renderRoom(online); pollOnline(); }
    else {
      const menu=$("#main-menu-dialog");
      menu.showModal();
      if(window.splashDone){
        gameFrames.animate(menu,[{opacity:0},{opacity:1}],{duration:280});
        gameFrames.animate($("#citadel"),[{opacity:0},{opacity:1}],{duration:380});
        menu.querySelectorAll(".main-menu-actions button").forEach((button,i)=>
          gameFrames.animate(button,[{opacity:0,translate:"0 7px"},{opacity:1,translate:"0 0"}],
            {duration:185,delay:35+i*17,fill:"backwards",easing:"ease-out"}));
      }
    }
  } catch (error) {
    setMessage("Avvia l'interfaccia con: python -m holywar.web", true);
    $("#end-turn-button").disabled = true;
  }
}

// Keep the full hand and both support columns visible on laptop displays.
function fitTable() {
  const scale = Math.min(1, innerWidth / 1440, innerHeight / 938);
  const shell = $(".app-shell");
  shell.style.zoom = innerWidth >= 1024 ? scale : 1;
  shell.style.setProperty("--table-width", Math.floor(innerWidth / Number(shell.style.zoom)) + "px");
  shell.style.setProperty("--table-height", Math.floor(innerHeight / Number(shell.style.zoom)) + "px");
  $("#card-context-menu").hidden = true;
  const sky = $("#citadel");
  const veil = $("#veil");
  veil.width = sky.width;
  veil.height = sky.height;
  veil.getContext("2d").drawImage(sky, 0, 0);
}
window.addEventListener("resize", fitTable);
fitTable();
window.addEventListener("DOMContentLoaded", boot, {once:true});
