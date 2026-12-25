const preferenceDefaults = {background:"citadel",font:"roman",theme:"bronze",motion:"system",speed:"1",spellTime:"1500",tooltips:"on"};
const preferences = {...preferenceDefaults};
const appearanceKey = "holywar.appearance.v1";
function applyAppearance(values) {
  for (const key of Object.keys(preferenceDefaults)) {
    const control = $("#pref-"+key);
    control.value = values[key];
    if (!control.value) control.value = preferenceDefaults[key];
    document.documentElement.dataset[key] = control.value;
  }
}
function readAppearance() {
  return Object.fromEntries(Object.keys(preferenceDefaults).map(key=>[key,$("#pref-"+key).value]));
}
try { applyAppearance(JSON.parse(localStorage.getItem(appearanceKey)) || preferenceDefaults); }
catch { applyAppearance(preferenceDefaults); }
Object.assign(preferences,readAppearance());
$("#options-form").addEventListener("change",()=>applyAppearance(readAppearance()));
$("#restore-look").onclick = () => applyAppearance(preferenceDefaults);
function saveAppearance() {
  const chosen = readAppearance();
  localStorage.setItem(appearanceKey,JSON.stringify(chosen));
  Object.assign(preferences,chosen);
}
function reduceMotion() {
  return preferences.motion === "reduced" || matchMedia("(prefers-reduced-motion: reduce)").matches;
}

const statHint = document.createElement("div");
statHint.id = "stat-hint";
statHint.hidden = true;
statHint.setAttribute("role","tooltip");
document.body.append(statHint);
function describeStat(node,card,key) {
  const entries = card.modifiers?.[key];
  if (!node || !entries?.length || preferences.tooltips === "off") return;
  const base = card["base_"+key];
  const lines = [(key === "strength" ? "ATK" : "Fede")+"  "+base+" → "+card[key]];
  for (const [source,amount] of entries) lines.push((amount>0?"+":"")+amount+"   "+source);
  node.classList.add("modified-stat");
  node.dataset.sign = Math.sign(card[key]-base);
  node.setAttribute("aria-label",lines.join(", "));
  node.dataset.tip=lines.join("\n");
}

let hintOwner, rankTimer;
function hideHint(){
  clearTimeout(rankTimer);
  statHint.hidden=true;
  hintOwner=null;
}
function hoverHint(event,ready=false){
  const node=event.target.closest?.("[data-tip]");
  if(!node?.dataset.tip || document.documentElement.dataset.tooltips==="off" || ui.drag) return hideHint();
  if(node===hintOwner && !statHint.hidden) return;
  if(!ready && node.matches(".player-panel .rank-token") && event.type!=="focusin"){
    hideHint();
    hintOwner=node;
    rankTimer=setTimeout(()=>{if(node.isConnected && node===hintOwner) hoverHint(event,true);},1000);
    return;
  }
  hintOwner=node;
  // A modal lives in the browser top layer. Its hints need the same parent.
  (node.closest("dialog[open]") || document.body).append(statHint);
  statHint.classList.toggle("medal-hint", Boolean(node.closest("#medals,.profile-badge,#badge-picker")));
  statHint.textContent=node.dataset.tip;
  statHint.hidden=false;
  const rect=node.getBoundingClientRect();
  const x=event.type==="focusin"?rect.left:event.clientX;
  const y=event.type==="focusin"?rect.top:event.clientY;
  statHint.style.left=Math.max(8,Math.min(innerWidth-statHint.offsetWidth-10,x+12))+"px";
  statHint.style.top=Math.max(8,y>statHint.offsetHeight+18?y-statHint.offsetHeight-12:
    Math.min(innerHeight-statHint.offsetHeight-8,y+18))+"px";
}
document.addEventListener("pointerover",hoverHint);
document.addEventListener("pointermove",event=>{
  if(statHint.hidden && hintOwner?.contains(event.target)) hoverHint(event);
});
document.addEventListener("focusin",event=>{
  if(event.target.matches(":focus-visible")) hoverHint(event);
});
document.addEventListener("pointerout",event=>{
  if(!hintOwner?.contains(event.relatedTarget)) hideHint();
});
for(const event of ["pointerdown","dragstart","scroll","focusout","close","keydown"])
  document.addEventListener(event,hideHint,true);
window.addEventListener("blur",hideHint);

function formatDuelTime(seconds){
  return Math.floor(seconds/60)+":"+String(seconds%60).padStart(2,"0");
}

function duelMetrics(game,players){
  const data=players.map(p=>{
    const row=game.records[p.index], totals=game.totals[p.index];
    return {...row,sin:totals.sin,plays:Object.values(totals.plays).reduce((a,b)=>a+b,0),
      average:row.turnsPlayed ? Math.round(row.turnSeconds/row.turnsPlayed) : null};
  });
  return [
    ["Peccato inflitto","sin"],["Danno massimo in un colpo","hit"],
    ["Danno massimo in un turno","maxTurnSin"],["Attacchi dichiarati","attackDeclarations"],
    ["Santi avversari distrutti in battaglia","battleKills"],
    ["Santi avversari scomunicati","saintsExiled"],["Carte avversarie scomunicate","enemyExiled"],
    ["Santi evocati","summonedSaints"],["Santi rievocati dal cimitero","revived"],
    ["Carte White evocate","whiteSummons"],["Carte giocate","plays"],["Carte pescate dal mazzo","drawn"],
    ["Peccato ricevuto","received",true],["Turni giocati","turnsPlayed"],
    ["Tempo medio per turno","average",true]
  ].map(([label,key,lower])=>{
    const values=data.map(row=>row[key]??null);
    const valid=values.filter(v=>v!=null);
    const best=valid.length ? (lower?Math.min:Math.max)(...valid) : null;
    const format=v=>v==null?"—":key==="average"?formatDuelTime(v):String(v);
    const leader=best==null || values[0]===values[1] ? -1 : values.indexOf(best);
    return {label,values:values.map(format),leader,best:format(best),
      owner:best==null?"—":leader===-1?"Pari":players[leader].name};
  });
}

function showDuelReport(game,players){
  const report=$("#duel-report"), table=$("#report-table");
  report.hidden=!game.records || !game.totals;
  if(report.hidden) return;
  const metrics=duelMetrics(game,players);
  const both=$("#report-both"), best=$("#report-best");
  function display(compare){
    both.setAttribute("aria-pressed",String(compare));
    best.setAttribute("aria-pressed",String(!compare));
    table.replaceChildren();
    const header=table.createTHead().insertRow();
    for(const text of ["Statistica",...(compare?players.map(p=>p.name):["Valore","Giocatore"])]){
      const th=document.createElement("th");
      th.textContent=text;
      header.append(th);
    }
    const body=table.createTBody();
    for(const metric of metrics){
      const row=body.insertRow(), label=document.createElement("th");
      label.scope="row";
      label.textContent=metric.label;
      row.append(label);
      (compare?metric.values:[metric.best,metric.owner]).forEach((value,i)=>{
        const cell=row.insertCell();
        cell.textContent=value;
        if(compare ? metric.leader===i : i===0) cell.className="report-high";
      });
    }
  }
  both.onclick=()=>display(true);
  best.onclick=()=>display(false);
  display(true);
}

function showOutcome(game) {
  if (game.winner != null && !$("#coaching").hidden) return window.practiceMenu(game);
  const dialog = $("#result-dialog");
  if (game.winner == null) {
    if (dialog.open) dialog.close();
    return;
  }
  if (dialog.dataset.match === game.match_id) return;
  dialog.dataset.match = game.match_id;
  const winner = game.players[game.winner], loser = game.players[1-game.winner];
  const shared = game.mode === "local" || game.spectator;
  const resigned = game.surrendered != null;
  dialog.dataset.result = shared ? "shared" : game.winner ? "loss" : "win";
  $("#outcome-mode").textContent = "Turno " + game.turn + "  ·  " + (resigned ? "Resa" : "Fine del duello");
  if(game.duration_seconds!=null) $("#outcome-mode").textContent+=" · "+formatDuelTime(game.duration_seconds);
  showDuelReport(game,[winner,loser]);
  $("#outcome").textContent = shared ? "Vince "+winner.name : game.winner ? "Sconfitta" : "Vittoria";
  const special = game.logs.findLast(line=>line.includes("vince il duello per effetto carta"));
  $("#outcome-reason").textContent = resigned ? loser.name+" si è arreso." :
    special || (loser.sin >= 100 ? loser.name+" ha raggiunto "+loser.sin+" Peccato." :
    game.logs.findLast(line=>line.includes("ha esaurito")) || game.logs.at(-1) || "Duello concluso.");
  $("#outcome-score").replaceChildren(...[winner,loser].map((p,i)=>{
    const row = document.createElement("section");
    const role = document.createElement("small"), name = document.createElement("strong"), score = document.createElement("span");
    role.textContent = i ? (resigned ? "Resa" : "Sconfitta") : "Vittoria";
    name.textContent = p.name;
    score.textContent = p.sin+" Peccato";
    row.append(role,name,score);
    if(p.rating){
      const label=document.createElement("b");
      const rank=ladder()[rankAt(p.rating.after)];
      label.textContent=rank.name+" · "+p.rating.after+" ELO ("+signed(p.rating.delta)+")";
      const distance=document.createElement("small");
      distance.textContent=rankProgress(p.rating.after);
      row.append(label,distance);
    }
    return row;
  }));
  if ($("#outcome-medals").dataset.match !== game.match_id) $("#outcome-medals").textContent = "";
  $("#result-home").hidden = game.mode === "online";
  $("#result-dialog [data-close-dialog]").textContent = game.mode === "online" ? "Continua" : "Vedi campo";
  dialog.showModal();
}
$("#result-home").onclick = () => {
  $("#result-dialog").close();
  returnToMainMenu();
};
