// Stable v2 medal IDs. A conceded win still affects rating and statistics.
const ranks=["","Bronzo","Argento","Oro","Platino"];
const ladder=()=>ui.config?.ladder||[];
const rankAt=elo=>Math.max(0,ladder().findLastIndex(r=>elo>=r.floor));
const signed=n=>n>0?"+"+n:String(n);
function rankProgress(elo){
  const divisions=ladder(), index=rankAt(elo), current=divisions[index], next=divisions[index+1];
  if(!current) return "";
  const lower=index?"Retrocessione a "+divisions[index-1].name+" tra "+(elo-current.floor+1)+" ELO":"Rango iniziale";
  return lower+" · "+(next?(next.floor-elo)+" ELO per "+next.name:"Rango massimo · ELO senza limite");
}
function milestones(history) {
  const games=history.filter(g=>["ai","online"].includes(g.mode) && !(g.won && g.resigned)).sort((a,b)=>a.id-b.id);
  const online=games.filter(g=>g.mode==="online");
  const wins=games.filter(g=>g.won);
  const onlineWins=online.filter(g=>g.won);
  const traditions=ui.config?.religions||[];
  const wonTraditions=new Set(wins.map(g=>g.religion).filter(r=>traditions.includes(r))).size;
  const counts=new Map();
  let total=0;
  for(const g of games) for(const [name,n] of Object.entries(g.plays||{})){
    counts.set(name,(counts.get(name)||0)+n);
    total+=n;
  }
  function streak(list){
    let best=0,current=0;
    for(const g of list){
      current=g.won?current+1:0;
      best=Math.max(best,current);
    }
    return best;
  }
  const max=fn=>games.reduce((n,g)=>Math.max(n,fn(g)||0),0);
  const clean=wins.filter(g=>g.finalSin===0).length;
  const entries=[];
  function add(name,text,value,tiers=[1],onlineOnly=false){
    const rank=tiers.filter(n=>value>=n).length;
    const earned=rank===tiers.length;
    const target=tiers[rank]??tiers.at(-1);
    entries.push({name,description:text.replace("{}",target),value:Math.min(value,target),target,earned,rank,tiers,onlineOnly});
  }
  function quick(list,onlineOnly){
    const turns=list.map(g=>g.turns).filter(t=>Number.isInteger(t) && t>=0);
    const best=turns.length?Math.min(...turns):null;
    const steps=[25,20,15,10,5];
    const level=steps.filter(t=>best!==null && best<t).length;
    add(onlineOnly?"Lampo in arena":"Prima dell’alba","Vinci in meno di "+(steps[level]??5)+" turni",level,[1,2,3,4,5],onlineOnly);
    entries.at(-1).progress="Record · "+(best??"—")+" turni";
  }
  add("Primo Duello","Concludi il primo duello",games.length);
  add("La prima corona","Vinci un duello",wins.length);
  add("Senza macchia","Vinci con 0 Peccato",clean);
  add("Sul filo","Vinci con almeno 90 Peccato",+wins.some(g=>g.finalSin>=90));
  add("Ultimo respiro","Vinci con 99 Peccato",+wins.some(g=>g.finalSin===99));
  add(traditions.length+" altari","Vinci con tutte le religioni",wonTraditions,[traditions.length||7]);
  add("Potere innato","Vinci giocando una Innata",+wins.some(g=>g.usedInnate));
  add("Potere controllato","Vinci senza giocare l’Innata presente nel mazzo",+wins.some(g=>g.hadInnate && !g.usedInnate));
  add("Senza reliquie","Vinci senza carte White o da 10 croci",+wins.some(g=>g.noWhiteTen));
  add("Voto di umiltà","Vinci con un mazzo di sole carte sotto le 7 croci",+wins.some(g=>g.lowDeck));
  add("Veterano","Concludi {} duelli",games.length,[10,50,100,250]);
  add("Custode","Ottieni {} vittorie",wins.length,[3,10,25,50]);
  add("Inarrestabile","Vinci {} duelli consecutivi",streak(games),[3,5,7,10]);
  add("Giudizio","Infliggi {} Peccato in totale",games.reduce((s,g)=>s+(g.sin||0),0),[100,500,1500,5000]);
  add("Forza titanica","Raggiungi {} ATK con un Santo",max(g=>g.peaks?.strength?.value),[10,25,50,100]);
  add("Fede incrollabile","Raggiungi {} Fede con un Santo",max(g=>g.peaks?.faith?.value),[10,25,50,100]);
  add("Reliquiario vivo","Gioca {} carte",total,[100,500,1500,5000]);
  add("Il prescelto","Gioca {} volte la stessa carta",Math.max(0,...counts.values()),[10,25,50,100]);
  add("Archivista","Gioca {} carte diverse",counts.size,[25,50,100,200]);
  add("Armato fino ai denti","Schiera un Santo con {} equipaggiamenti",max(g=>g.gear),[1,3,5,7]);
  add("Molte vie","Vinci con {} religioni diverse",wonTraditions,[3,4,5,7]);
  add("Versatilità","Gioca {} carte diverse in un duello",max(g=>Object.keys(g.plays||{}).length),[5,10,20,40]);
  add("Rituale perfetto","Vinci {} volte con 0 Peccato",clean,[1,2,3,5]);
  add("Rovina","Distruggi {} carte sul campo avversario in un turno",max(g=>g.enemyDestroyed),[3,6,9,12]);
  add("Sacrificio supremo","Distruggi {} carte sul tuo campo con effetti tuoi in un turno",max(g=>g.ownDestroyed),[3,6,10,15]);
  quick(wins,false);
  add("Sfidante","Concludi {} duelli online",online.length,[10,50,100,250],true);
  add("Conquistatore","Vinci {} duelli online",onlineWins.length,[3,10,25,50],true);
  add("Dominio","Vinci {} duelli online consecutivi",streak(online),[3,5,7,10],true);
  const peak=online.reduce((n,g)=>g.rating?Math.max(n,rankAt(g.rating.after)+1):n,0);
  const steps=[1,7,13,18];
  const next=steps.find(n=>n>peak)??18;
  add("Ascesa","Raggiungi "+(ladder()[next-1]?.name.split(" ")[0]||"Bronzo"),peak,steps,true);
  entries.at(-1).progress=ladder()[peak-1]?.name||"Non classificato";
  quick(onlineWins,true);
  return entries.map((m,id)=>({...m,id}));
}
function medalName(m){
  return m.name+(m.tiers.length>1 && m.rank?" · "+(m.tiers.length===5 && m.rank===5?"Diamante":ranks[m.rank]):"");
}
function displayMilestones(games) {
  const medals = milestones(games);
  const pane = $("#medals");
  pane.replaceChildren();
  const total = document.createElement("p");
  total.textContent = medals.filter(m=>m.earned).length+" / "+medals.length+" completati · IA e online · Le rese avversarie non danno progressi";
  pane.append(total);
  const grid = document.createElement("div");
  grid.className = "medal-grid";
  for (const medal of medals) {
    const item = document.createElement("section");
    item.className = medal.earned ? "earned" : "";
    const title = document.createElement("h3"), desc = document.createElement("p"), bar = document.createElement("progress");
    const count = document.createElement("small");
    title.textContent = medal.name;
    const grade=medal.rank && medal.tiers.length>1 ? ranks[medal.rank]||"Diamante" : "";
    if(medal.onlineOnly){
      item.classList.add("online-only");
      const mode=document.createElement("small");
      mode.textContent="PvP";
      mode.dataset.tip="Solo online";
      title.append(mode);
    }
    const star=document.createElement("span");
    star.className="rank-star grade-"+medal.rank;
    star.textContent=medal.rank?"★ ":"☆ ";
    title.prepend(star);
    if(medal.earned) title.prepend(profiles.badge(medal.id));
    if(medal.tiers.length>1) item.dataset.tip=medal.tiers.map((n,i)=>(ranks[i+1]||"Diamante")+" · "+(medal.id===29?ladder()[n-1].name:medal.tiers.length===5?"< "+[25,20,15,10,5][i]:n)).join(" / ");
    desc.textContent = medal.description;
    bar.setAttribute("aria-label",medal.name);
    bar.max = medal.target;
    bar.value = medal.value;
    count.textContent = medal.earned ? (grade||"Ottenuta") : medal.progress || medal.value+" / "+medal.target;
    if(grade) star.dataset.tip=medalName(medal);
    item.append(title,desc,bar,count);
    grid.append(item);
  }
  pane.append(grid);
}
