const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const source = name => fs.readFileSync(path.join(__dirname, "../web_concept", name), "utf8");

test("Rilascio diretto nella metà avversaria, anche sopra gli slot", () => {
  const script = source("live.js");
  const ui = {drag:{type:"attack",targets:["direct"]}};
  const direct = {dataset:{directAttack:"direct"}};
  const resolve = Function("ui", "$", script.slice(script.indexOf("function resolveDropElement"),
    script.indexOf("function handleSpellDrag")) + ";return resolveDropElement")(ui, () => direct);
  const field = {querySelector:()=>({getBoundingClientRect:()=>({top:390,height:20})})};
  const drop = (area, clientY) => resolve({clientY, target:{closest(selector){
    if (selector === ".battlefield") return area === "field" ? field : null;
    return selector.split(", ").includes(area) ? {} : null;
  }}});
  for (const area of [".territory-enemy", ".enemy-support", ".enemy-defense-line", ".enemy-attack-line", "field"])
    assert.equal(drop(area,250),direct);
  assert.equal(drop("field",450),null);
  assert.equal(drop(".territory-player",810),null);
  ui.drag.targets = ["a1"];
  assert.equal(drop("field",250),null);
});

test("Il colpo diretto raggiunge la mano del difensore in entrambe le direzioni", () => {
  for (const actor of [0,1]) {
    const hits = [];
    const node = id => ({
      style:{}, classList:{add(){}}, append(){}, setAttribute(){}, removeAttribute(){}, remove(){},
      cloneNode:()=>node("copy"),
      getBoundingClientRect:()=>({left:200,top:actor?700:0,width:100,height:70}),
      animate(frames){hits.push({id,frames}); return {finished:Promise.resolve()};}
    });
    const document = {body:node("body"), createElement:()=>node("flight")};
    const motion = Function("$","document","reduceMotion","gameFrames",source("motion.js")+";return duelMotion")(node,document,()=>false,{animate:(target,...args)=>target.animate(...args)});
    const previous = {viewer_index:0,match_id:1,players:[],events:[]};
    const game = {...previous,events:[{seq:1,kind:"attack",uid:"u",actor,target:null}]};
    const cards = new Map([["u",{node:node("attacker"),rect:{left:200,top:350,width:100,height:70}}]]);
    motion.run(previous,game,cards,cards);
    assert.equal(hits.at(-1).id,actor?".hand-cards":".enemy-hand");
    const impact = hits.find(h=>h.id==="flight").frames[2].translate;
    assert.equal(Math.sign(parseFloat(impact.split(" ")[1])),actor?1:-1);
  }
});
