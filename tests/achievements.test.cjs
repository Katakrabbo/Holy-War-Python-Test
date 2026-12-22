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
  assert.equal(empty.length,31);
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
