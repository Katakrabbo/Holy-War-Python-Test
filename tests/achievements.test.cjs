const assert = require("node:assert/strict");
const test = require("node:test");
const vm = require("node:vm");
const fs = require("node:fs");
const religions = Array.from({length:7}, (_,i)=>"Religion "+i);
const ladder = Array.from({length:18}, (_,i)=>({floor:i*60,name:"Division "+i}));
const medals = vm.runInNewContext(
  fs.readFileSync(require.resolve("../web_concept/achievements.js"),"utf8")+"\nmilestones",
  {ui:{config:{religions,ladder}}}
);
const win = {mode:"online", won:true, religion:religions[0], turns:4, finalSin:0,
  usedInnate:true, sin:150, plays:{Cura:10}, rating:{after:1200}};

test("La resa avversaria e il PvP locale non avanzano alcun traguardo", ()=>{
  const empty = medals([]);
  assert.equal(empty.length,49+religions.length);
  assert.deepEqual(medals([{...win,resigned:true},{...win,mode:"local"}]),empty);
  assert.equal(medals([{...win,won:false,resigned:true}])[0].earned,true);
});

test("Serie e limiti di turno distinguono IA e online", ()=>{
  const games = religions.map((religion,id)=>({...win,id,religion,mode:"ai",turns:5}));
  const ai = medals(games);
  assert.equal(ai[5].earned,true);
  assert.equal(ai[12].rank,3);
  assert.equal(ai[25].rank,4);
  assert.ok(ai.filter(m=>m.onlineOnly).every(m=>m.value===0));
  const online = medals([...games,win]);
  assert.equal(online[29].earned,true);
  assert.equal(online[30].rank,5);
  assert.equal(medals([{...win,turns:25}])[30].rank,0);
});

test("I nuovi record non attribuiscono al vecchio storico dati mancanti", ()=>{
  const old=medals([win]);
  assert.ok(old.slice(31,38).every(m=>m.record===0 && m.rank===0));
  assert.equal(old[38].record,1);
  assert.ok(old.slice(39,38+religions.length).every(m=>m.record===0));
});

test("Ogni religione conserva il proprio record anche oltre il Platino", ()=>{
  const games=Array.from({length:53},(_,id)=>({...win,id}));
  const result=medals([...games,{...win,religion:religions[1]}]);
  assert.equal(result[38].rank,4);
  assert.equal(result[38].record,53);
  assert.equal(result[38].value,50);
  assert.equal(result[39].record,1);
  assert.deepEqual(Array.from(result[38].tiers),[1,10,25,50]);
});

test("Massimi e conteggi usano solo vittorie valide e non sommano le carte", ()=>{
  const valid={...win,startingDeckSize:70,singletonDeck:true,singleRarity:true,
    playedSpell:false,finalExcommunicated:12,finalGraveyard:0,finalDeck:0};
  const invalid={...valid,startingDeckSize:100,finalExcommunicated:22};
  const result=medals([valid,valid,{...valid,mode:"ai"},{...invalid,won:false},
    {...invalid,resigned:true},{...invalid,mode:"local"}]);
  assert.deepEqual(Array.from(result.slice(31,38),m=>m.record),[70,3,3,3,12,3,3]);
  assert.deepEqual(Array.from(result.slice(31,38),m=>m.rank),[3,2,2,2,2,2,2]);
  const full=medals(Array(11).fill(invalid));
  assert.ok(full.slice(31,38).every(m=>m.earned));
  assert.equal(full[35].record,22);
  assert.equal(full[37].record,11);
});

test("Record per duello, totali e vittorie speciali restano distinti", ()=>{
  const duel={...win,revived:17,enemyExiled:37,longestStay:22,whiteSummons:7,
    wipeSize:11,strengthGap:23,received:207,lastTurnSin:46,opponentTurn:true,
    summonedSaints:0,attackDeclarations:0};
  const list=medals([duel,{...duel,won:false,received:280,lastTurnSin:55}]).slice(-11);
  assert.deepEqual(Array.from(list,m=>m.record),[23,17,1,37,22,11,1,1,14,207,46]);
  assert.deepEqual(Array.from(list,m=>m.rank),[1,4,1,4,4,1,1,1,1,4,2]);
  assert.equal(list[3].value,30);
  assert.ok(medals([{...win,won:false}]).slice(-11).every(m=>m.record===0));
  const below=medals([{...duel,strengthGap:19,received:99,lastTurnSin:29,
    summonedSaints:1,attackDeclarations:1,opponentTurn:false}]).slice(-11);
  for(const i of [0,2,6,7,9,10]) assert.equal(below[i].rank,0);
});

test("Senza pietà avanza a 30, 45, 70 e 100 Peccato nell’ultimo turno", ()=>{
  for(const [i,threshold] of [30,45,70,100].entries()){
    assert.equal(medals([{...win,lastTurnSin:threshold-1}]).at(-1).rank,i);
    assert.equal(medals([{...win,lastTurnSin:threshold}]).at(-1).rank,i+1);
  }
});

test("Filtri, ordinamento e descrizione del grado ottenuto", ()=>{
  const element=()=>({
    children:[], dataset:{}, style:{setProperty(){}}, classList:{add(){}},
    append(...nodes){this.children.push(...nodes);},
    prepend(...nodes){this.children.unshift(...nodes);},
    replaceChildren(...nodes){this.children=nodes;},setAttribute(){}
  });
  const pane=element(), status={value:"all"}, order={value:"asc"}, search={value:""};
  const controls={"#medals":pane,"#medal-status":status,"#medal-order":order,"#medal-search":search};
  const source=fs.readFileSync(require.resolve("../web_concept/achievements.js"),"utf8");
  const profile=fs.readFileSync(require.resolve("../web_concept/profile.js"),"utf8");
  const badge=profile.slice(profile.indexOf("function badge("),profile.indexOf("function show("));
  vm.runInNewContext(source+"\n"+badge+"\nconst profiles={badge}; displayMilestones(games);",{
    ui:{config:{religions:Array.from({length:11},(_,i)=>"Rel "+i),ladder}},
    document:{createElement:element},$:id=>controls[id],games:[{...win,enemyExiled:37,lastTurnSin:30}]
  });
  const sections=pane.children[1].children;
  assert.equal(sections.length,60);
  const names=()=>pane.children[1].children.map(row=>row.children[0].textContent);
  const asc=names();
  assert.deepEqual(asc,[...asc].sort((a,b)=>a.localeCompare(b,"it",{numeric:true})));
  order.value="desc";
  order.onchange();
  assert.deepEqual(names(),asc.reverse());
  status.value="earned";
  search.value="ULTIMO TURNO";
  search.oninput();
  assert.deepEqual(names(),["Senza pietà"]);
  assert.match(pane.children[1].children[0].dataset.tip,/almeno 30 Peccato nell’ultimo turno · Bronzo/);
  status.value="locked";
  status.onchange();
  assert.deepEqual(names(),[]);
  status.value="all";
  search.value="inquisitore";
  search.oninput();
  assert.deepEqual(names(),["Inquisitore"]);
  const item=pane.children[1].children[0];
  assert.doesNotMatch(item.dataset.tip,/Record/);
  assert.equal(item.children[0].children[0].dataset.tip,"Inquisitore · Scomunica 30 carte avversarie in un duello · Platino");
  assert.equal(item.children[2].value,30);
});

test("Ogni traguardo ha un emblema distinto e il profilo ricostruisce il tier dal record", ()=>{
  const source=fs.readFileSync(require.resolve("../web_concept/achievements.js"),"utf8");
  const {all,art,seals,tier}=vm.runInNewContext(source+
    "\n({all:milestones([]),art:medalArt,seals:medalSeals,tier:badgeTier})",
    {ui:{config:{religions:Array.from({length:11},(_,i)=>"Rel "+i),ladder}}});
  assert.equal(new Set(seals).size,60);
  assert.equal(seals.length,all.length);
  for(const medal of all){
    assert.equal(tier(medal,medal.record),0);
    const designs=new Set();
    medal.tiers.forEach((value,i)=>{
      const record=[25,30].includes(medal.id)?[24,19,14,9,4][i]:value;
      const rank=tier(medal,record);
      assert.equal(rank,i+1,medal.name);
      const svg=art(medal.id,rank,medal.tiers.length===1);
      assert.ok(svg.includes(seals[medal.id]));
      designs.add(svg.replace(/seal[0-9]+/g,"seal"));
    });
    assert.equal(designs.size,medal.tiers.length);
  }
  assert.match(art(53,4,false),/seal-glint/);
  assert.doesNotMatch(art(53,3,false),/seal-glint/);
  assert.match(art(30,5,false),/seal-star/);
});
