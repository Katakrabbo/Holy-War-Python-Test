const test=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");

function extract(file,start,end){
  const source=fs.readFileSync(require.resolve("../web_concept/"+file+".js"),"utf8");
  return source.slice(source.indexOf("function "+start+"("),source.indexOf("function "+end+"("));
}

test("La top 5 conta le partite, conserva la composizione più recente e ignora i mazzi mancanti",()=>{
  const favorites=vm.runInNewContext(extract("archive","favorites","showFavorites")+"\nfavorites");
  const games=Array.from({length:7},(_,i)=>({religion:"Nordica",deck:{id:i+1,name:"M"+i},won:false}));
  games.unshift({religion:"Nordica",won:true,deck:{id:5,name:"Rinominato",cards:[["Sif",2]]}});
  games.push({religion:"Nordica",won:true});
  const top=favorites(games,true);
  assert.equal(top.length,5);
  assert.equal(top[0].name,"Rinominato");
  assert.equal(top[0].cards[0][1],2);
  assert.equal(top[0].played,2);
  assert.equal(top[0].wins,1);
  assert.equal(favorites(games,false)[0].played,9);
});

test("Il riepilogo segue il giocatore anche a posti invertiti e distingue parità e dati assenti",()=>{
  const metrics=vm.runInNewContext(extract("interface","formatDuelTime","showDuelReport")+"\nduelMetrics");
  const rows=metrics({records:[{hit:10,turnSeconds:36,turnsPlayed:1},{hit:20,turnSeconds:50,turnsPlayed:2}],
    totals:[{plays:{},sin:30},{plays:{},sin:30}]},[{index:1,name:"B"},{index:0,name:"A"}]);
  assert.equal(rows[0].owner,"Pari");
  assert.equal(rows[1].owner,"B");
  assert.equal(rows[1].values.join(","),"20,10");
  assert.equal(rows[2].best,"—");
  assert.equal(rows.at(-1).owner,"B");
  assert.equal(rows.at(-1).best,"0:25");
});
