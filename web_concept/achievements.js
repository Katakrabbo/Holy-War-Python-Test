// Evaluate completed matches only. Old entries contribute the data they contain.
function milestones(games) {
  const wins = games.filter(g=>g.won);
  const traditions = new Set(["Cristianesimo","Mitologia Norrena","Animismo","Egiziane","Ph-DakGaph","Ombre Maya","Taoismo"]);
  const wonTraditions = new Set(wins.map(g=>g.religion).filter(r=>traditions.has(r))).size;
  const favorite = new Map();
  let total = 0, streak = 0, longest = 0;
  for (const game of games) {
    streak = game.won ? streak + 1 : 0;
    longest = Math.max(longest,streak);
    for (const [name,n] of Object.entries(game.plays || {})) {
      favorite.set(name,(favorite.get(name)||0)+n);
      total += n;
    }
  }
  const max = fn => games.reduce((n,g)=>Math.max(n,fn(g)||0),0);
  // Badge IDs are persisted locally and used in PvP. Append new entries at the end.
  return [
    ["Primo rito","Concludi il primo duello",games.length,1],
    ["La prima corona","Vinci un duello",wins.length,1],
    ["Veterano","Concludi 25 duelli",games.length,[25,50,100,250]],
    ["Custode","Ottieni 10 vittorie",wins.length,[10,25,50,100]],
    ["Inarrestabile","Vinci 3 duelli consecutivi",longest,[3,5,10,15]],
    ["Senza macchia","Vinci con 0 Peccato senza resa avversaria",+wins.some(g=>g.finalSin===0 && !g.resigned),1],
    ["Sul filo","Vinci con almeno 90 Peccato",+wins.some(g=>g.finalSin>=90),1],
    ["Giudizio","Infliggi 500 Peccato in totale",games.reduce((s,g)=>s+(g.sin||0),0),[500,1500,5000,10000]],
    ["Forza titanica","Raggiungi 15 ATK con un Santo",max(g=>g.peaks?.strength?.value),15],
    ["Fede incrollabile","Raggiungi 25 Fede con un Santo",max(g=>g.peaks?.faith?.value),25],
    ["Reliquiario vivo","Gioca 100 carte",total,[100,300,750,1500]],
    ["Il prescelto","Gioca 10 volte la stessa carta",Math.max(0,...favorite.values()),[10,25,50,100]],
    ["Archivista","Gioca 30 carte diverse",favorite.size,[30,60,120,200]],
    ["Armato fino ai denti","Schiera un Santo con 3 equipaggiamenti",max(g=>g.gear),3],
    ["Tre sentieri","Vinci con 3 religioni diverse",new Set(wins.map(g=>g.religion).filter(Boolean)).size,3],
    ["Sfidante","Concludi 3 duelli online",games.filter(g=>g.mode==="online").length,[3,10,25,50]],
    ["Conquistatore","Vinci 3 duelli online",wins.filter(g=>g.mode==="online").length,[3,10,20,40]],
    ["Maestro del Custode","Vinci 5 duelli contro l’IA",wins.filter(g=>g.mode==="ai").length,[5,15,30,60]],
    ["Versatilità","Gioca 12 carte diverse in un duello",max(g=>Object.keys(g.plays||{}).length),12],
    ["Ultimo respiro","Vinci a 99 Peccato senza resa avversaria",+wins.some(g=>g.finalSin===99 && !g.resigned),1],
    ["Sette altari","Vinci con tutte e sette le religioni",wonTraditions,7],
    ["Rituale perfetto","Vinci 3 volte a 0 Peccato senza resa avversaria",wins.filter(g=>g.finalSin===0 && !g.resigned).length,[3,5,10,20]]
  ].map(([name,description,value,goal],id)=>{
    const tiers=Array.isArray(goal)?goal:[goal];
    const rank=tiers.filter(n=>value>=n).length;
    const earned=rank===tiers.length;
    const target=tiers[rank]??tiers.at(-1);
    if(tiers.length>1) description=description.replace(/\d+/,String(target));
    return {id,name,description,value:Math.min(value,target),target,earned,rank,tiers};
  });
}
const ranks=["","Bronzo","Argento","Oro","Platino"];
function medalName(m){
  return m.name+(m.tiers.length>1 && m.rank?" · "+ranks[m.rank]:"");
}
function displayMilestones(games) {
  const medals = milestones(games);
  const pane = $("#medals");
  pane.replaceChildren();
  const total = document.createElement("p");
  total.textContent = medals.filter(m=>m.earned).length+" / "+medals.length+" completati · Duelli conclusi su questo dispositivo";
  pane.append(total);
  const grid = document.createElement("div");
  grid.className = "medal-grid";
  for (const medal of medals) {
    const item = document.createElement("section");
    item.className = medal.earned ? "earned" : "";
    const title = document.createElement("h3"), desc = document.createElement("p"), bar = document.createElement("progress");
    const count = document.createElement("small");
    title.textContent = medalName(medal);
    const star=document.createElement("span");
    star.className="rank-star grade-"+medal.rank;
    star.textContent=medal.rank?"★ ":"☆ ";
    title.prepend(star);
    if(medal.earned) title.prepend(profiles.badge(medal.id));
    if(medal.tiers.length>1) item.title=medal.tiers.map((n,i)=>ranks[i+1]+" · "+n).join(" / ");
    desc.textContent = medal.description;
    bar.max = medal.target;
    bar.value = medal.value;
    count.textContent = medal.earned ? "Medaglia ottenuta" : medal.value+" / "+medal.target;
    item.append(title,desc,bar,count);
    grid.append(item);
  }
  pane.append(grid);
}
