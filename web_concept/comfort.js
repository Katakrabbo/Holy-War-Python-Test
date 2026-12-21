$("#menu-play").onclick = () => {
  const modes = $("#play-modes");
  modes.hidden = !modes.hidden;
  $("#menu-play").setAttribute("aria-expanded", String(!modes.hidden));
};

function organizeChoices(list, options) {
  list.classList.remove("spatial");
  if (!options.length || options.length !== list.children.length) return;
  const labels = Array.from(list.children);
  const rows = new Map();
  options.forEach((option,i) => {
    const match = /^(Attacco|Difesa) ([123])$/.exec(option.zone);
    if (!match) return;
    const rival = option.side === "Avversario";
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
          tile.title = "Posizione " + slot + " senza bersagli validi";
        }
        row.append(tile);
      }
      formation.append(row);
    }
    list.prepend(formation);
  }
  options.forEach((option,i) => {
    const location = labels[i].querySelector("small");
    if (location && option.side && !labels[i].closest(".choice-row"))
      location.textContent = (option.side === "Tuo" ? "Tu" : option.side) + " · " + option.zone;
  });
  if (options.length >= 8 && !rows.size && options.some(o=>o.card)) {
    const search = document.createElement("input");
    search.type = "search";
    search.className = "target-search";
    search.placeholder = "Filtra per carta, tipo o effetto";
    search.setAttribute("aria-label",search.placeholder);
    search.onkeydown = event => { if (event.key === "Enter") event.preventDefault(); };
    search.oninput = () => labels.forEach((label,i) => {
      const {card, label:text} = options[i];
      label.hidden = !label.querySelector("input:checked") &&
        ![text,card?.type,card?.effect].join(" ").toLowerCase().includes(search.value.trim().toLowerCase());
    });
    list.prepend(search);
  }
}

function markEquipment(button,card) {
  if (!card.equipment?.length) return;
  const badge = document.createElement("span");
  badge.className = "equipment-count";
  badge.textContent = "◆ " + card.equipment.length;
  button.title = [button.title, "Equipaggiamenti", ...card.equipment.map(e=>e.name)].filter(Boolean).join("\n");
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
  });
}

const actionQueues = new Map();
function presentActions(previous,game) {
  const fresh = previous?.match_id !== game.match_id;
  const changed = fresh || previous?.viewer_index !== game.viewer_index;
  if (changed) {
    for (const [zone, queue] of actionQueues) {
      clearTimeout(queue.timer);
      zone.hidden = true;
    }
    actionQueues.clear();
  }
  if (!changed) {
    const field = p => [...p.attack,...p.defense,...p.artifacts,p.building].filter(Boolean);
    const present = new Set(game.players.flatMap(field).flatMap(c=>c.equipment||[]).map(e=>e.uid));
    previous.players.forEach((player,i) => {
      for (const host of field(player)) {
        const lost = host.equipment?.filter(item=>!present.has(item.uid));
        if (!lost?.length) continue;
        const zone = $(i ? ".action-zone.rival" : ".action-zone.own");
        enqueueAction(zone, {kind:"detach",type:"Maledizione",name:lost.map(c=>c.name).join(" · "),
          actorName:host.name,uid:host.uid});
      }
    });
  }
  const last = fresh ? 0 : previous?.events?.at(-1)?.seq || 0;
  const events = (game.events || []).filter(e => e.seq > last && (!e.preparation || game.preparation));
  for (const event of events) {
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
  const spell = ["Benedizione","Maledizione"].includes(action.type);
  const verb = {play:spell ? "Attiva" : "Gioca", activate:"Effetto", attack:"Attacca", detach:"Equip. rimosso"}[action.kind];
  const face = document.createElement("div");
  face.className = "card-preview " + cardTheme(action.type);
  face.innerHTML = crestFor(cardTheme(action.type));
  const title = document.createElement("small"), name = document.createElement("strong");
  title.textContent = action.actorName + " · " + verb + (action.chain ? " · Catena" : "");
  name.textContent = action.name;
  zone.replaceChildren(face,title,name);
  zone.hidden = false;
  const source = $(".battlefield [data-uid='" + CSS.escape(action.uid) + "']");
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const direction = zone.classList.contains("rival") ? -1 : 1;
    zone.animate([{opacity:0,translate:"0 "+direction*36+"px"},{opacity:1,translate:"0 0",offset:.2},
      {opacity:1,offset:.87},{opacity:0}],{duration:1480});
    if (source && action.kind !== "play") source.animate([{filter:"brightness(1)"},{filter:"brightness(1.7)",translate:"0 "+(action.kind==="attack"?-direction*24:0)+"px"},{filter:"brightness(1)"}],700);
  }
  queue.timer = setTimeout(()=>nextAction(zone,queue),1500);
}
