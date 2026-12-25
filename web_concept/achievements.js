// Stable v2 medal IDs. A conceded win still affects rating and statistics.
const medalGrades=["","Bronzo","Argento","Oro","Platino","Diamante"];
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
    entries.push({name,record:value,template:text,description:text.replace("{}",target),value:Math.min(value,target),target,earned,rank,tiers,onlineOnly});
  }
  function quick(list,onlineOnly){
    const turns=list.map(g=>g.turns).filter(t=>Number.isInteger(t) && t>=0);
    const best=turns.length?Math.min(...turns):null;
    const steps=[25,20,15,10,5];
    const level=steps.filter(t=>best!==null && best<t).length;
    add(onlineOnly?"Lampo in arena":"Prima dell’alba","Vinci in meno di "+(steps[level]??5)+" turni",level,[1,2,3,4,5],onlineOnly);
    entries.at(-1).record=best;
    entries.at(-1).progress=(best??"—")+" turni";
  }
  add("Primo Duello","Concludi il primo duello",games.length);
  add("La prima corona","Vinci un duello",wins.length);
  add("Senza macchia","Vinci con 0 Peccato",clean);
  add("Sul filo","Vinci con almeno 90 Peccato",wins.filter(g=>g.finalSin>=90).length);
  add("Ultimo respiro","Vinci con 99 Peccato",wins.filter(g=>g.finalSin===99).length);
  add(traditions.length+" altari","Vinci con tutte le religioni",wonTraditions,[traditions.length||7]);
  add("Potere innato","Vinci giocando una Innata",wins.filter(g=>g.usedInnate).length);
  add("Potere controllato","Vinci senza giocare l’Innata presente nel mazzo",wins.filter(g=>g.hadInnate && !g.usedInnate).length);
  add("Senza reliquie","Vinci senza carte White o da 10 croci",wins.filter(g=>g.noWhiteTen).length);
  add("Voto di umiltà","Vinci con un mazzo di sole carte sotto le 7 croci",wins.filter(g=>g.lowDeck).length);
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
  // Append only. Existing profiles store numeric medal IDs.
  function challenge(name, description, record, tiers=[1,3,5,10], unit="vittorie"){
    add(name, description, record, tiers);
    const entry=entries.at(-1);
    entry.description=entry.description.replace("Vinci 1 volte", "Vinci una volta");
    Object.assign(entry, {record, unit});
  }
  const winningCount = predicate => wins.filter(predicate).length;
  const winningMax = key => wins.reduce((best,g)=>Math.max(best,g[key]??0),0);
  challenge("Grande biblioteca","Vinci con almeno {} carte nel reliquiario iniziale",
    winningMax("startingDeckSize"),[45,55,70,100],"carte");
  challenge("Pezzi unici","Vinci {} volte con una sola copia di ogni carta nel reliquiario iniziale",
    winningCount(g=>g.singletonDeck===true));
  challenge("Un solo rango","Vinci {} volte con tutte le carte del reliquiario iniziale della stessa rarità",
    winningCount(g=>g.singleRarity===true));
  challenge("Voto di silenzio","Vinci {} volte senza giocare né Benedizioni né Maledizioni",
    winningCount(g=>g.playedSpell===false));
  challenge("Esilio di massa","Vinci con almeno {} tue carte scomunicate a fine duello",
    winningMax("finalExcommunicated"),[5,10,15,20],"carte");
  challenge("Tombe vuote","Vinci {} volte con il tuo cimitero vuoto a fine duello",
    winningCount(g=>g.finalGraveyard===0));
  challenge("Fino all’ultima carta","Vinci {} volte con il tuo reliquiario vuoto a fine duello",
    winningCount(g=>g.finalDeck===0));
  for(const religion of traditions){
    challenge("Campione · "+religion,"Vinci {} volte con "+religion,
      winningCount(g=>g.religion===religion),[1,10,25,50]);
  }
  challenge("Davide contro Golia","Attacca e sconfiggi un Santo avversario con un Santo con almeno 20 Forza in meno",
    max(g=>g.strengthGap),[20],"Forza di divario");
  challenge("Risorgere dalle ceneri","Evoca {} Santi dal cimitero in un duello",
    max(g=>g.revived),[3,5,10,15],"Santi");
  challenge("Eresia","Vinci senza evocare Santi",winningCount(g=>g.summonedSaints===0),[1]);
  challenge("Inquisitore","Scomunica {} carte avversarie in un duello",
    max(g=>g.enemyExiled),[5,10,20,30],"carte");
  challenge("Immortale","Mantieni lo stesso Santo in campo per {} turni consecutivi",
    max(g=>g.longestStay),[5,10,15,20],"turni");
  challenge("Armageddon","Svuota entrambi i campi con un solo effetto, partendo da almeno 5 carte per parte",
    max(g=>g.wipeSize),[10],"carte");
  challenge("Stratega","Vinci senza dichiarare attacchi",winningCount(g=>g.attackDeclarations===0),[1]);
  challenge("Contrattacco","Vinci durante il turno avversario",winningCount(g=>g.opponentTurn===true),[1]);
  challenge("Divinità","Evoca {} carte White in totale",
    games.reduce((sum,g)=>sum+(g.whiteSummons||0),0),[10,25,50,100],"carte");
  challenge("Sopravvissuto","Vinci dopo aver subito almeno {} Peccato complessivi in un duello",
    winningMax("received"),[100,125,150,200],"Peccato");
  challenge("Senza pietà","Vinci infliggendo almeno {} Peccato nell’ultimo turno",
    winningMax("lastTurnSin"),[30,45,70,100],"Peccato");
  return entries.map((m,id)=>({...m,id}));
}
// Paths in a 24×24 seal, indexed by the persistent achievement IDs.
const medalSeals=[
  "M12 1L15 9L23 12L15 15L12 23L9 15L1 12L9 9Z",
  "M2 5L8 11L12 2L16 11L22 5L19 17H5ZM5 20H19",
  "M12 2Q-4 21 12 22Q28 21 12 2ZM8 14Q8 18 12 18",
  "M2 12H7L10 3L14 21L17 12H22",
  "M4 3H20M4 21H20M6 4Q6 10 12 12Q18 14 18 20H6Q6 14 12 12Q18 10 18 4ZM10 7H14",
  "M2 9L12 2L22 9ZM5 11V18M12 11V18M19 11V18M2 21H22",
  "M13 1L4 14H11L9 23L20 9H13Z",
  "M12 2L21 6Q21 17 12 22Q3 17 3 6ZM7 12L11 16L17 9",
  "M4 8L8 3H16L20 8L12 19ZM2 22L22 2",
  "M21 3Q1 3 5 18Q21 22 21 3ZM3 22L15 10",
  "M3 4L12 10L21 4V9L12 15L3 9ZM4 14L12 20L20 14",
  "M6 3H18V9Q18 16 12 16Q6 16 6 9ZM6 6H2Q2 12 7 12M18 6H22Q22 12 17 12M12 16V21M7 21H17",
  "M12 2Q21 9 20 15Q19 22 12 22Q0 21 5 8L9 12ZM12 13L9 19L12 22L15 19Z",
  "M3 13L13 3L20 10L10 20ZM16 13L23 20M2 22H11",
  "M3 19L15 7L21 3L17 10L6 21ZM6 12L12 18M3 16L8 21",
  "M12 2L20 6V12Q19 19 12 22Q5 19 4 12V6ZM12 6V17M8 10H16",
  "M3 6H16V22H3ZM7 2H21V18M7 11H12M7 15H12",
  "M5 5H19V21H5ZM12 8L15 13L12 18L9 13Z",
  "M2 5Q8 3 12 7Q16 3 22 5V20Q16 18 12 22Q8 18 2 20ZM12 7V22",
  "M5 6L12 2L19 6V16H15V11H9V16H5ZM5 16L12 22L19 16M12 2V7",
  "M12 2L16 12L12 22L8 12ZM2 12H8M16 12H22M5 5L7 7M17 17L19 19M5 19L7 17M17 7L19 5",
  "M2 7L12 2L22 7L12 12ZM2 12L12 17L22 12M2 17L12 22L22 17",
  "M12 2Q16 8 12 16Q8 8 12 2ZM12 20Q2 20 2 9Q9 11 12 20Q15 11 22 9Q22 20 12 20Z",
  "M2 21V5H6V10H10L8 14L12 21ZM22 21V5H18V10H14L16 14L13 21Z",
  "M2 19H22M5 22H19M7 13L17 3L21 3L21 7L11 17ZM4 9L15 20",
  "M2 18H22M6 15A6 6 0 0 1 18 15M12 3V6M3 7L5 9M21 7L19 9M8 22H16",
  "M5 22V2L21 5L16 10L21 15L5 12",
  "M3 3L8 4L21 21M21 3L16 4L3 21M2 15L9 22M15 22L22 15",
  "M12 2L21 9L18 19L12 22L6 19L3 9ZM12 6L16 15L12 13L8 15Z",
  "M2 20L9 8L12 13L16 6L22 20ZM16 6V1L22 3L16 4",
  "M2 7H9M2 12H6M2 17H9M14 5A7 7 0 1 0 14.1 5ZM14 8V12L18 14M12 2H16",
  "M2 5H7V21H2ZM10 3H14V21H10ZM16 6L20 5L23 19L19 20Z",
  "M12 2L22 12L12 22L2 12ZM12 8V16M10 10L12 8",
  "M3 7H21M3 12H21M3 17H21",
  "M4 16L6 13V9Q6 3 12 3Q18 3 18 9V13L20 16ZM10 20Q12 23 14 20M2 22L22 2",
  "M10 4H4V20H10M8 12H22L16 6M22 12L16 18",
  "M5 21V9A7 7 0 0 1 19 9V21M2 21H22M9 10H15",
  "M3 6Q12 1 21 6V18Q12 23 3 18ZM3 6Q12 12 21 6M7 14H17",
  "M10 2H14V8H21V12H14V22H10V12H3V8H10Z",
  "M5 22V2L19 11L5 15M19 22L5 9",
  "M12 22V8M5 21H19M12 2L4 12H7L2 17H22L17 12H20Z",
  "M12 11A4.5 4.5 0 1 0 11.9 11ZM12 11V22M5 13H19M12 14L5 21M12 14L19 21",
  "M12 2L21 8L18 19L12 22L5 18L3 9L12 6L17 12L11 17L8 12",
  "M12 5A7 7 0 1 0 12.1 5ZM12 1V5M12 19V23M1 12H5M19 12H23M8 10H16M10 14H14",
  "M12 2A10 10 0 1 0 12.1 2ZM12 2A5 5 0 0 0 12 12A5 5 0 0 1 12 22M12 7H12.1M12 17H12.1",
  "M3 20H9V17C-1 10 6 3 12 3S25 10 15 17V20H21",
  "M2 4Q12 7 22 4M3 9H21M7 6L5 22M17 6L19 22M12 6V9",
  "M2 21H22V17H18V12H15V7H9V12H6V17H2ZM12 7V2",
  "M12 2V22M12 11Q2 11 4 3L8 7M12 11Q22 11 20 3L16 7M8 18H16",
  "M3 3Q5 12 12 12Q19 12 21 3M12 12V22M8 22H16M12 2A2.5 2.5 0 1 0 12.1 2",
  "M12 22L9 14L3 11L1 3L9 9L12 6L15 9L23 3L21 11L15 14ZM12 6V2H16",
  "M2 12Q12 1 22 12Q12 23 2 12ZM9 12A3 3 0 1 0 15 12A3 3 0 1 0 9 12M4 22L20 2",
  "M2 9L6 4H18L22 9L12 22ZM2 9H22M8 9L12 4L16 9L12 22Z",
  "M12 12C-2 -6 -2 30 12 12S26 30 12 12Z",
  "M3 4L10 9L12 1L14 9L22 5L17 13L23 18L15 17L12 23L9 17L1 18L7 13Z",
  "M4 21H20L18 17H6ZM7 17L11 11L5 12L3 8L12 2L17 5L19 17M10 7H11",
  "M10 3L2 11L10 19V14Q19 14 22 22Q22 8 10 8Z",
  "M4 7Q12 1 20 7Q12 13 4 7ZM2 12L10 15L12 22L14 15L22 12L18 19L12 22L6 19Z",
  "M12 22L3 13C-2 4 8 1 12 7C16 1 26 4 21 13ZM4 12H8L10 9L13 16L16 12H20",
  "M16 2L3 14H10L7 22L21 9H14ZM3 4L6 6M18 18L21 21"
];

// The record is already shared with the equipped badge, including in online matches.
function badgeTier(m,record){
  if(record==null) return m.rank;
  if(m.id===25 || m.id===30) return [25,20,15,10,5].filter(n=>record<n).length;
  return m.tiers.filter(n=>record>=n).length;
}

const medalMetals=[
  ["#88949f","#53616b","#303b44","#17232f"],
  ["#ffdeb0","#d98750","#78391d","#471e18"],
  ["#ffffff","#bbd1e8","#657691","#172840"],
  ["#fff9b4","#ffc54b","#984810","#502613"],
  ["#faffff","#a3efff","#648ed6","#132e5a"],
  ["#ffffff","#e5c4ff","#9063fa","#31195d"]
];
let sealNumber=0;
function medalArt(id,rank,single){
  const special=(single && rank>0 && [4,49,51,54,59].includes(id)) || rank===5 || (rank===4 && ([12,16,17,25,27,29,30,50,52,53,57,58].includes(id) || (id>=38 && id<=48)));
  const tier=single && rank ? 3 : rank;
  const [light,mid,shadow,ink]=medalMetals[tier];
  const uid="seal"+(++sealNumber);
  const gold=special?"#ffd579":mid;
  const gradient="url(#"+uid+")";
  const wing='<path d="M37 50Q17 44 2 17Q2 42 17 51L7 48Q12 62 25 65L15 66Q22 76 37 74Z" fill="'+gradient+'" stroke="'+ink+'" stroke-width="2"/>'+
    '<path d="M8 34Q18 49 34 55M15 54L32 62M21 66L31 69" fill="none" stroke="'+shadow+'" stroke-width="2"/>';
  const jewel='<path d="M60 7L67 16L60 24L53 16Z" fill="'+light+'" stroke="'+gold+'" stroke-width="2"/>';
  const points=Array.from({length:rank},(_,i)=>{
    const x=60+(i-(rank-1)/2)*10;
    return '<path d="M'+x+' 80l4 4-4 4-4-4Z" fill="'+light+'" stroke="'+ink+'"/>';
  }).join("");
  const ring=tier>=4?'M60 14L86 24L100 50L93 78L60 97L27 78L20 50L34 24Z':
    tier===3?'M60 16L87 25L98 53L86 81L60 93L34 81L22 53L33 25Z':
    tier===2?'M60 16L95 33V59Q95 81 60 96Q25 81 25 59V33Z':
    'M60 18A36 36 0 1 0 60 90A36 36 0 1 0 60 18';
  const flash='<path d="M0 -9L2 -2L8 0L2 2L0 9L-2 2L-8 0L-2 -2Z" fill="white"/>';
  return `<svg viewBox="0 0 120 108" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient id="${uid}" x2=".45" y2="1">
        <stop stop-color="${light}"/><stop offset=".35" stop-color="${mid}"/>
        <stop offset=".51" stop-color="${shadow}"/><stop offset=".72" stop-color="${light}"/>
        <stop offset="1" stop-color="${mid}"/>
      </linearGradient>
      <radialGradient id="${uid}b" cx=".35" cy=".2" r=".85">
        <stop stop-color="${shadow}"/><stop offset=".95" stop-color="${ink}"/>
      </radialGradient>
      ${special?'<clipPath id="'+uid+'c"><circle cx="60" cy="54" r="32"/></clipPath>':""}
    </defs>
    <path d="M36 67L25 103L42 97L51 107L60 76L69 107L78 97L95 103L84 67Z" fill="${shadow}" stroke="${mid}" stroke-width="2"/>
    ${special?wing+'<g transform="translate(120 0) scale(-1 1)">'+wing+'</g>':""}
    <path d="${ring}" fill="${gradient}" stroke="${gold}" stroke-width="2.4"/>
    <circle cx="60" cy="54" r="32" fill="url(#${uid}b)" stroke="${ink}" stroke-width="2"/>
    <circle cx="60" cy="54" r="28" fill="none" stroke="${gold}" stroke-width="1.8" stroke-dasharray="${tier>2?'12 2.66':'2 4.28'}"/>
    <path d="${medalSeals[id]}" transform="translate(37.2 31.2) scale(1.9)" fill="none" stroke="${light}" stroke-width="2.35" stroke-linecap="round" stroke-linejoin="round"/>
    ${points}
    ${special?`<path d="M42 25L36 8L51 15L60 2L69 15L84 8L78 25Q60 20 42 25Z" fill="#ffd579" stroke="#975112" stroke-width="1.4"/>
      <path d="M60 7L65 14L60 20L55 14Z" fill="${shadow}"/>
      <g clip-path="url(#${uid}c)"><path class="seal-glint" d="M0 15H11L-22 93H-33Z" fill="white"/></g>
      <g transform="translate(88 33)"><g class="seal-star">${flash}</g></g>
      <g transform="translate(29 70) scale(.72)"><g class="seal-star late">${flash}</g></g>`:tier>=3?jewel:""}
  </svg>`;
}

function medalDescription(m,rank){
  const level=Math.max(0,rank-1);
  if(m.id===25 || m.id===30) return "Vinci in meno di "+[25,20,15,10,5][level]+" turni";
  if(m.id===29) return "Raggiungi "+(ladder()[m.tiers[level]-1]?.name.split(" ")[0]||"Bronzo");
  return m.template.replace("{}",m.tiers[level]).replace("Vinci 1 volte","Vinci una volta");
}
function medalName(m){
  return m.name+(m.tiers.length>1 && m.rank?" · "+(m.tiers.length===5 && m.rank===5?"Diamante":medalGrades[m.rank]):"");
}
function displayMilestones(games) {
  const medals = milestones(games);
  const pane = $("#medals");
  pane.replaceChildren();
  const total = document.createElement("p");
  total.textContent = medals.filter(m=>m.rank>0).length+" medaglie ottenute · "+medals.filter(m=>m.earned).length+" / "+medals.length+" completati · IA e online · Le rese avversarie non danno progressi";
  pane.append(total);
  const grid = document.createElement("div");
  grid.className = "medal-grid";
  const status=$("#medal-status"), order=$("#medal-order"), search=$("#medal-search");
  const empty=document.createElement("p");
  empty.textContent="Nessun achievement trovato.";
  pane.append(grid,empty);
  function update(){
    const query=search.value.trim().toLocaleLowerCase("it");
    const visible=medals.filter(m=>{
      if(status.value==="earned" && !m.rank || status.value==="locked" && m.rank) return false;
      return !query || [m.name,m.description,...m.tiers.map((_,i)=>medalDescription(m,i+1))]
        .some(text=>text.toLocaleLowerCase("it").includes(query));
    });
    const direction=order.value==="desc" ? -1 : 1;
    visible.sort((a,b)=>direction*a.name.localeCompare(b.name,"it",{numeric:true}));
    empty.hidden=visible.length>0;
    grid.replaceChildren(...visible.map(section));
  }
  status.onchange=order.onchange=search.oninput=update;
  update();
  function section(medal){
    const item = document.createElement("section");
    item.className = medal.earned ? "earned" : "";
    const title = document.createElement("h3"), desc = document.createElement("p"), bar = document.createElement("progress");
    const count = document.createElement("small");
    title.textContent = medal.name;
    const grade=medal.rank && medal.tiers.length>1 ? medalGrades[medal.rank]||"Diamante" : "";
    if(medal.onlineOnly){
      item.classList.add("online-only");
      const mode=document.createElement("small");
      mode.textContent="PvP";
      mode.dataset.tip="Solo online";
      title.append(mode);
    }
    const seal=profiles.badge(medal.id,medal.record);
    title.prepend(seal);
    item.dataset.tier=String(medal.rank);
    if(medal.tiers.length>1) item.dataset.tip=medal.tiers.map((n,i)=>(medalGrades[i+1]||"Diamante")+" · "+(medal.id===29?ladder()[n-1].name:medal.tiers.length===5?"< "+[25,20,15,10,5][i]:n)).join(" / ");
    desc.textContent = medal.description;
    bar.setAttribute("aria-label",medal.name);
    bar.max = medal.target;
    bar.value = medal.value;
    count.textContent = medal.earned ? (grade||"Ottenuta") : medal.progress || medal.value+" / "+medal.target;
    if(grade && !medal.earned) count.textContent=grade+" · "+count.textContent;
    item.dataset.tip=[seal.dataset.tip,item.dataset.tip].filter(Boolean).join("\n");
    item.append(title,desc,bar,count);
    return item;
  }
}
