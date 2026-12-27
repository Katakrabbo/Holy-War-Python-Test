function chooseMode(open) {
  $("#play-modes").hidden = !open;
  $(".main-menu-actions").hidden = open;
  $(open ? "#menu-single-player" : "#menu-play").focus();
}
$("#menu-play").onclick = () => chooseMode(true);
$("#mode-back").onclick = () => chooseMode(false);
function handleHomeEscape(event) {
  event.preventDefault();
  if (!$("#play-modes").hidden) chooseMode(false);
}
$("#main-menu-dialog").addEventListener("cancel", handleHomeEscape);
document.addEventListener("keydown", event => {
  if (event.key !== "Escape" || !$("#main-menu-dialog").open || $("dialog[open]:not(#main-menu-dialog)")) return;
  handleHomeEscape(event);
}, true);
$("#main-menu-dialog").addEventListener("close", () => chooseMode(false));

function organizeChoices(list, options) {
  list.classList.remove("spatial");
  if (!options.length || options.length !== list.children.length) return;
  const labels = Array.from(list.children);
  const rows = new Map();
  const groups = new Map();
  options.forEach((option,i) => {
    const match = /^(Attacco|Difesa) ([123])$/.exec(option.zone);
    const rival = option.side === "Avversario";
    if (!match) {
      if (!option.side || !option.zone) return;
      const zone = option.zone.replace(/^Artefatto \d+$/, "Artefatti");
      const key = option.side + ":" + zone;
      if (!groups.has(key)) groups.set(key, {rival, zone, cards: []});
      groups.get(key).cards.push(labels[i]);
      return;
    }
    const rank = rival ? (match[1] === "Difesa" ? 0 : 1) : (match[1] === "Attacco" ? 2 : 3);
    if (!rows.has(rank)) rows.set(rank, new Map());
    rows.get(rank).set(+match[2], labels[i]);
  });
  if (rows.size) {
    list.classList.add("spatial");
    const formation = document.createDocumentFragment();
    for (const [rank, slots] of [...rows].sort(([a],[b]) => a-b)) {
      const row = document.createElement("section");
      row.className = "choice-row " + (rank < 2 ? "rival" : "own");
      const heading = document.createElement("strong");
      heading.textContent = ["Avversario · Difesa","Avversario · Attacco","Tu · Attacco","Tu · Difesa"][rank];
      row.append(heading);
      for (let slot = 1; slot <= 3; slot++) {
        const tile = slots.get(slot) || document.createElement("small");
        if (!slots.has(slot)) {
          tile.textContent = "—";
          tile.dataset.tip = "Posizione " + slot + " senza bersagli validi";
        }
        row.append(tile);
      }
      formation.append(row);
    }
    list.prepend(formation);
  }
  for (const {rival, zone, cards} of [...groups.values()].sort((a,b) => a.rival - b.rival)) {
    const section = document.createElement("section");
    section.className = "choice-group " + (rival ? "rival" : "own");
    const heading = document.createElement("strong");
    heading.textContent = (rival ? "Avversario" : "Tu") + " · " + zone;
    section.setAttribute("aria-label", heading.textContent);
    section.append(heading, ...cards);
    list.append(section);
  }
  if (options.length >= 8 && !rows.size && options.some(o=>o.card)) {
    const search = document.createElement("input");
    search.type = "search";
    search.className = "target-search";
    search.placeholder = "Filtra per carta, tipo o effetto";
    search.setAttribute("aria-label",search.placeholder);
    search.onkeydown = event => { if (event.key === "Enter") event.preventDefault(); };
    search.oninput = () => {
      labels.forEach((label,i) => {
        const {card, label:text} = options[i];
        label.hidden = !label.querySelector("input:checked") &&
          ![text,card?.type,card?.effect].join(" ").toLowerCase().includes(search.value.trim().toLowerCase());
      });
      list.querySelectorAll(".choice-group").forEach(group => {
        group.hidden = !group.querySelector(".effect-choice:not([hidden])");
      });
    };
    list.prepend(search);
  }
}

function markEquipment(button,card) {
  if (!card.equipment?.length) return;
  const badge = document.createElement("span");
  badge.className = "equipment-count";
  badge.textContent = "◆ " + card.equipment.length;
  button.dataset.tip = [button.dataset.tip, "Equipaggiamenti", ...card.equipment.map(e=>e.name)].filter(Boolean).join("\n");
  button.append(badge);
}

function showEquipment(card) {
  const box = $("#equipment-list");
  box.replaceChildren();
  if (!card.equipment?.length) return;
  card.equipment.forEach((item,i) => {
    const heading = document.createElement("strong"), effect = document.createElement("p");
    heading.textContent = "◆ " + (i+1) + "/" + card.equipment.length + " · " + item.name;
    effect.textContent = item.effect || "Nessun testo effetto.";
    box.append(heading,effect);
    if(item.can_activate && ui.state.can_act && !ui.state.chain.active) {
      const use=document.createElement("button");
      use.textContent="Attiva "+item.name;
      use.onclick=()=>sendAction({type:"activate", source:"equipment"+item.uid});
      box.append(use);
    }
  });
}

const actionQueues = new Map();
function presentActions(previous,game) {
  const fresh = previous?.match_id !== game.match_id;
  const changed = fresh || previous?.viewer_index !== game.viewer_index;
  if (changed) {
    for (const [zone, queue] of actionQueues) {
      clearTimeout(queue.timer);
      zone.getAnimations().forEach(animation => animation.cancel());
      zone.hidden = true;
    }
    actionQueues.clear();
  }
  const last = fresh ? 0 : previous?.events?.at(-1)?.seq || 0;
  const events = (game.events || []).filter(e => e.seq > last && (!e.preparation || game.preparation));
  for (const event of events) {
    if (event.kind !== "play" || !["Benedizione","Maledizione"].includes(event.type)) {
      if (event.kind !== "play" && event.kind !== "attack" && !reduceMotion()) {
        const node = $(".battlefield [data-uid='" + CSS.escape(event.uid) + "']");

        if (node) gameFrames.animate(node,[{filter:"brightness(1)"},{filter:"brightness(1.7)"},{filter:"brightness(1)"}],700);
      }
      continue;
    }
    const rival = event.actor !== game.viewer_index;
    const zone = $(rival ? ".action-zone.rival" : ".action-zone.own");
    enqueueAction(zone,{...event, actorName:game.players[+rival].name, chain:game.chain.active});
  }
}

function enqueueAction(zone,action) {
  if (!actionQueues.has(zone)) actionQueues.set(zone,{pending:[],timer:null});
  const queue = actionQueues.get(zone);
  queue.pending.push(action);
  if (!queue.timer) nextAction(zone,queue);
}

function nextAction(zone,queue) {
  const action = queue.pending.shift();
  if (!action) {
    zone.hidden = true;
    zone.replaceChildren();
    queue.timer = null;
    return;
  }
  const verb = "Attiva";
  const face = document.createElement("div");
  face.className = "card-preview " + cardTheme(action.type);
  face.innerHTML = crestFor(cardTheme(action.type));
  const title = document.createElement("small"), name = document.createElement("strong");
  title.textContent = action.actorName + " · " + verb + (action.chain ? " · Catena" : "");
  name.textContent = action.name;
  zone.replaceChildren(face,title,name);
  zone.hidden = false;
  zone.getAnimations().forEach(animation => animation.cancel());
  const duration = Number(preferences.spellTime);
  if (!reduceMotion()) {
    const direction = zone.classList.contains("rival") ? -1 : 1;
    gameFrames.animate(zone,[{opacity:0,translate:"0 "+direction*36+"px"},{opacity:1,translate:"0 0",offset:.2},
      {opacity:1,offset:.87},{opacity:0}],{duration,fill:"forwards"});
  }
  queue.timer = setTimeout(()=>nextAction(zone,queue),duration);
}
