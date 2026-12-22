// Evaluate completed matches only. Old entries contribute the data they contain.
function milestones(games) {
  const wins = games.filter(g=>g.won);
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
  return [
    ["Primo rito","Concludi il primo duello",games.length,1],
    ["La prima corona","Vinci un duello",wins.length,1],
    ["Veterano","Concludi 25 duelli",games.length,25],
    ["Custode","Ottieni 10 vittorie",wins.length,10],
    ["Inarrestabile","Vinci 3 duelli consecutivi",longest,3],
    ["Senza macchia","Vinci con 0 Peccato senza resa avversaria",+wins.some(g=>g.finalSin===0 && !g.resigned),1],
    ["Sul filo","Vinci con almeno 90 Peccato",+wins.some(g=>g.finalSin>=90),1],
    ["Giudizio","Infliggi 500 Peccato in totale",games.reduce((s,g)=>s+(g.sin||0),0),500],
    ["Forza titanica","Raggiungi 15 ATK con un Santo",max(g=>g.peaks?.strength?.value),15],
    ["Fede incrollabile","Raggiungi 25 Fede con un Santo",max(g=>g.peaks?.faith?.value),25],
    ["Reliquiario vivo","Gioca 100 carte",total,100],
    ["Il prescelto","Gioca 10 volte la stessa carta",Math.max(0,...favorite.values()),10],
    ["Archivista","Gioca 30 carte diverse",favorite.size,30],
    ["Armato fino ai denti","Schiera un Santo con 3 equipaggiamenti",max(g=>g.gear),3],
    ["Tre sentieri","Vinci con 3 religioni diverse",new Set(wins.map(g=>g.religion).filter(Boolean)).size,3]
  ].map(([name,description,value,target])=>({name,description,value:Math.min(value,target),target,earned:value>=target}));
}
function displayMilestones(games) {
  const medals = milestones(games);
  const pane = $("#medals");
  pane.replaceChildren();
  const total = document.createElement("p");
  total.textContent = medals.filter(m=>m.earned).length+" / "+medals.length+" sbloccati · Duelli conclusi su questo dispositivo";
  pane.append(total);
  const grid = document.createElement("div");
  grid.className = "medal-grid";
  for (const medal of medals) {
    const item = document.createElement("section");
    item.className = medal.earned ? "earned" : "";
    const title = document.createElement("h3"), desc = document.createElement("p"), bar = document.createElement("progress");
    const count = document.createElement("small");
    title.textContent = (medal.earned ? "✦ " : "◇ ")+medal.name;
    desc.textContent = medal.description;
    bar.max = medal.target;
    bar.value = medal.value;
    count.textContent = medal.earned ? "Completato" : medal.value+" / "+medal.target;
    item.append(title,desc,bar,count);
    grid.append(item);
  }
  pane.append(grid);
}
