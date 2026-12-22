// Each scene keeps stable card identities so the same piece travels between zones.
// Frames specify the visible counters and the destination of each piece (0..2).
function mountDemonstration(container, chapter, training) {
  const scenes = [
    {
      zones:["Attacco", "Campo avversario", "Peccato"],
      pieces:["Santo|✦ 4 Forza"],
      frames:[
        ["Il tuo Santo ha 4 Forza. Davanti a lui non ci sono Santi avversari.", ["Pronto","Libero","96 / 100"],[0]],
        ["Attacca direttamente il giocatore.", ["","Attacco diretto","96 + 4"],[1]],
        ["Con 100 Peccato l’avversario perde.", ["","Colpo riuscito","100 / 100"],[0]]
      ]
    },
    {
      zones:["Catalogo","Reliquiario","Copie di Brigante"],
      pieces:["Brigante|6 Croci","Brigante|6 Croci"],
      frames:[
        ["Nel mazzo ci sono già due Briganti. A 6 Croci il limite è tre.",["Disponibili","44 carte","2 / 3"],[0,0]],
        ["Aggiungi il terzo Brigante. Ora hai 45 carte.",["","45 carte","3 / 3"],[1,0]],
        ["La quarta copia resta fuori. Per aggiungere un altro Santo scegli un nome diverso.",["Limite raggiunto","45 carte","3 / 3"],[1,0]]
      ]
    },
    {
      zones:["I tuoi mazzi","Copia di lavoro","Catalogo"],
      pieces:["Mazzo iniziale|45 carte","Copia|45 carte","Cura|Benedizione"],
      frames:[
        ["Apri un mazzo iniziale che vuoi conservare.",["Originale","",""],[0,-1,2]],
        ["Con Salva copia ottieni un secondo mazzo indipendente.",["Originale","Salva copia",""],[0,1,2]],
        ["Aggiungi Cura e salva. Cambia solo la copia.",["45 carte","46 carte",""],[0,1,1]]
      ]
    },
    {
      zones:["Mano","Bordo campo","Attacco"],
      pieces:["Innata|Prima azione","Guerriero|Costo 5"],
      frames:[
        ["Hai un’Innata e un Santo. Prima di scegliere, controlla il bordo campo.",["5 carte","Libero","Libero"],[0,0]],
        ["Gioca l’Innata prima del Santo per conservarne l’effetto.",["4 carte","Attiva","Libero"],[1,0]],
        ["Schiera il Guerriero. All’avversario il campo resta nascosto fino al lancio.",["3 carte","Attiva","Coperto"],[1,2]]
      ]
    },
    {
      zones:["Reliquiario","La tua mano","Spazi liberi"],
      pieces:["Prima|Pescata","Seconda|Pescata","Terza|In cima"],
      frames:[
        ["Inizi con sei carte in mano. Puoi pescarne al massimo due.",["3 in cima","6 / 8","2"],[0,0,0]],
        ["Pesca la prima carta.",["2 in cima","7 / 8","1"],[1,0,0]],
        ["La mano è piena. La terza carta rimane nel Reliquiario.",["1 in cima","8 / 8","0"],[1,1,0]]
      ]
    },
    {
      zones:["Difesa","Attacco","Cimitero"],
      pieces:["Riserva|✦ 3  ◈ 5","Santo|✦ 2  ◈ 2"],
      frames:[
        ["Due Santi nella stessa colonna. Quello davanti è ferito e ha 2 Fede su 7.",["In attesa","2 Fede","0 Peccato"],[0,1]],
        ["Il Santo davanti viene sconfitto. Ricevi 7 Peccato, pari alla sua Fede iniziale.",["In attesa","Libero","+7 Peccato"],[0,2]],
        ["La riserva avanza nella posizione libera davanti a sé.",["Libera","In prima linea","+7 Peccato"],[1,2]]
      ]
    },
    {
      zones:["Prima linea","Santi avversari","Peccato nemico"],
      pieces:["Santo|✦ 6 Forza"],
      frames:[
        ["L’avversario è a 94. Cerca la zona di attacco diretto sopra il terreno.",["Pronto","Nessun Santo","94 / 100"],[0]],
        ["Trascina il Santo fino alla zona rossa e rilascialo.",["","Via libera","94 + 6"],[2]],
        ["I 6 punti di Forza diventano Peccato. Duello vinto.",["Ha attaccato","","100 / 100"],[0]]
      ]
    },
    {
      zones:["Mano","Spazi Artefatto","Cimitero"],
      pieces:["Acqua|Artefatto","Terra|Artefatto"],
      frames:[
        ["Tre spazi occupati. L’ultimo Artefatto va nello spazio libero.",["2 carte","3 / 4",""],[0,0]],
        ["Acqua entra nel quarto spazio. Ora puoi sostituire un Artefatto.",["1 carta","4 / 4",""],[1,0]],
        ["Gioca Terra. Il motore sostituisce l’ultimo Artefatto utilizzabile.",["0 carte","4 / 4","Acqua"],[2,1]]
      ]
    },
    {
      zones:["Mano","Primo alleato","Secondo alleato"],
      pieces:["Cura Rapida|Benedizione","Santo|◈ Fede","Santo|◈ Fede"],
      frames:[
        ["Cura Rapida richiede due alleati diversi.",["Costo 0","2 Fede","4 Fede"],[0,1,2]],
        ["Seleziona entrambi i Santi e conferma.",["2 / 2","Selezionato","Selezionato"],[0,1,2]],
        ["Entrambi guadagnano 3 Fede. La Benedizione va al Cimitero.",["Risolta","5 Fede","7 Fede"],[-1,1,2]]
      ]
    },
    {
      zones:["Mano","Risposte","Cimitero"],
      pieces:["Preghiera|−5 Peccato"],
      frames:[
        ["Hai 5 Peccato. Dopo una giocata si apre la finestra di risposta.",["5 Peccato","Tocca a te",""],[0]],
        ["Scegli Preghiera dalla barra. Per conservarla avresti potuto passare.",["5 Peccato","In risoluzione",""],[1]],
        ["Il tuo Peccato scende a zero. Se nessuno può rispondere, la catena termina.",["0 Peccato","Chiusa","1 carta"],[2]]
      ]
    },
    {
      zones:["Riserva","Terreno","Peccato"],
      pieces:["Token Albero|◈ 2 Fede"],
      frames:[
        ["Un effetto ti permette di evocare un Token Albero.",["Token","Libero","12 / 100"],[0]],
        ["Scegli uno spazio libero per il Token.",["","In gioco","12 / 100"],[1]],
        ["Il Token sconfitto scompare. Il tuo Peccato non aumenta.",["","Libero","12 / 100"],[-1]]
      ]
    },
    {
      zones:["Difesa nemica","Attacco nemico","Il tuo lato"],
      pieces:["Riserva|◈ 4 Fede","Santo|◈ 2 Fede","Attaccante|✦ 3 Forza"],
      frames:[
        ["Il primo bersaglio ha una riserva alle spalle.",["In attesa","2 Fede","Pronto"],[0,1,2]],
        ["Il tuo Santo lo sconfigge con 3 Forza.",["In attesa","Sconfitto",""],[0,-1,1]],
        ["La riserva avanza. Il prossimo attacco dovrà ancora affrontare un Santo.",["Libera","4 Fede","Ha attaccato"],[1,-1,2]]
      ]
    }
  ];
  const {zones,pieces,frames} = chapter===11+workshops.length ? scenes[11] :
    chapter<11 ? scenes[chapter] : workshopScene(chapter-11);
  container.innerHTML = `<div class="demo-field">
    ${zones.map(name=>`<div class="demo-zone"><small>${name}</small><strong></strong></div>`).join("")}
    </div><div class="demo-control">
    <button class="button button-quiet" data-prev aria-label="Passaggio precedente">‹</button>
    <div aria-live="polite"><small></small><span></span></div>
    <button class="button button-primary" data-step></button></div>`;
  const field = container.querySelector(".demo-field");
  const counters = field.querySelectorAll("strong");
  const columns = [...field.querySelectorAll(".demo-zone")];
  const prompt = document.createElement("small");
  prompt.className = "demo-prompt";
  container.append(prompt);
  const cards = pieces.map((piece,i) => {
    const [name,stat] = piece.split("|");
    const el = document.createElement("div");
    el.className = "demo-piece";
    el.innerHTML = `<span aria-hidden="true">${["✦","◈","✧"][i]}</span><b>${name}</b><small>${stat}</small>`;
    if(chapter>=11 && chapter<11+workshops.length){
      const types=["blessing","saint","blessing","artifact","saint","blessing","saint","building","blessing","saint","saint","curse","curse","saint","saint","building","saint","artifact"];
      el.querySelector("span").innerHTML=crestFor(types[chapter-11]);
    }
    field.append(el);
    return el;
  });
  const forward = container.querySelector("[data-step]");
  const back = container.querySelector("[data-prev]");
  let current = 0, timer;
  function show(n) {
    current = n;
    const [caption, labels, places] = frames[n];
    const controls = container.querySelector(".demo-control");
    controls.querySelector("small").textContent = `PASSAGGIO ${n+1} / ${frames.length}`;
    controls.querySelector("span").textContent = caption;
    forward.textContent = n === frames.length-1 ? "Rivedi" : "Avanti ›";
    back.disabled = n === 0;
    counters.forEach((counter,i) => {
      counter.textContent = labels[i];
      counter.classList.toggle("changed", n > 0 && labels[i] !== frames[n-1][1][i]);
    });
    const next = frames[n+1]?.[2];
    const moving = next ? places.findIndex((from,i) => from >= 0 && next[i] >= 0 && next[i] !== from) : -1;
    const destination = moving < 0 ? -1 : next[moving];
    columns.forEach((column,i) => column.classList.toggle("destination", i === destination));
    const sequence=chapter>=11 && chapter<11+workshops.length;
    prompt.hidden = moving < 0;
    prompt.textContent = moving < 0 ? "" : "Trascina " + pieces[moving].split("|")[0] + " verso “" + zones[destination] + "” oppure seleziona la zona illuminata.";
    if(sequence && moving>=0) prompt.textContent="Seleziona il passaggio illuminato per seguire la risoluzione.";
    cards.forEach((card,i) => {
      card.classList.toggle("movable", i === moving);
      card.draggable = i === moving;
      card.style.zIndex = i === moving ? 2 : 1;
      const col = places[i];
      const stack = places.slice(0,i).filter(v=>v===col).length;
      const count = places.filter(v=>v===col).length;
      const spread = stack - (count-1)/2;
      if (col >= 0) card.style.left = (100 * (col+.5)/3 + spread*6) + "%";
      card.style.opacity = col < 0 ? 0 : 1;
      card.style.transform = `translate(-50%, -50%) rotate(${spread*8}deg) scale(${col < 0 ? .65 : 1})`;
    });
  }
  field.addEventListener("dragstart", event => {
    if (!event.target.classList.contains("movable")) return;
    clearInterval(timer);
    event.stopPropagation();
    event.dataTransfer.setData("application/x-holywar-lesson", "move");
    event.dataTransfer.effectAllowed = "move";
  });
  field.addEventListener("dragover", event => {
    if (event.dataTransfer.types.includes("application/x-holywar-lesson")) event.preventDefault();
  });
  field.addEventListener("drop", event => {
    if (!event.dataTransfer.types.includes("application/x-holywar-lesson")) return;
    event.preventDefault();
    event.stopPropagation();
    if (event.target.closest(".destination")) forward.click();
    else prompt.textContent = "Riprova sulla zona con il bordo dorato.";
  });
  field.onclick = event => {
    if (event.target.closest(".destination")) forward.click();
  };
  forward.onclick = () => {clearInterval(timer);show((current+1)%frames.length);};
  back.onclick = () => {clearInterval(timer);show(current-1);};
  show(0);
  if (!training && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    timer = setInterval(() => {
      show(current+1);
      if (current === frames.length-1) clearInterval(timer);
    },4300);
  }
  return () => clearInterval(timer);
}
