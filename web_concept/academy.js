// The guide and exercises share the same rules and examples.
(() => {
  const chapters = [
    ["Obiettivo del duello",
     "In due, ognuno difende il proprio campo. Il Peccato aumenta quando perdi Santi, subisci attacchi diretti o risolvi certi effetti. A 100 o più perdi. Alcune carte prevedono condizioni speciali.",
     "Nella versione digitale perdi anche se non hai più carte nel Reliquiario né in mano e non hai Santi nelle due linee. Un Artefatto da solo non ti salva. Controlla i contatori a sinistra prima di terminare il turno.",
     "Hai 96 Peccato e subisci 4 danni diretti. Cosa succede?", ["Resto in gioco fino a 101", "Perdo la partita"], 1,
     "96 + 4 = 100. La soglia si applica appena la raggiungi."],
    ["Costruire il Reliquiario",
     "Apri Deck Editor, scegli Nuovo, nome e religione. Cerca per nome o effetto. Aggiungi con + e rimuovi con −. Servono almeno 45 carte. Le Croci limitano le copie, la Fede determina il costo base.",
     "Da 1 a 3 Croci puoi usare 5 copie per nome. Da 4 a 6 ne puoi usare 3. Da 7 a 9 puoi usare 10 carte totali, una per nome. A 10 Croci puoi usarne 3 totali, una per nome. Una sola Croce Bianca. Controlla anche le limitazioni nel testo delle carte.",
     "Hai già tre copie della stessa carta da 5 Croci. Quale scelta è legale?", ["Aggiungere un quarto esemplare", "Scegliere una carta diversa da 5 Croci"], 1,
     "La fascia 4–6 limita le copie dello stesso nome, senza un tetto complessivo di fascia."],
    ["Gestire i mazzi",
     "La curva indica quante carte hanno ciascun costo base. La riga in basso mostra il costo, quella in alto il numero di carte. Sconti e bonus durante la partita possono modificarlo. Prova a distribuire i costi per poter giocare più carte in un turno.",
     "Salva deck aggiorna il mazzo aperto. Salva copia crea un mazzo separato. Per esportare più mazzi seleziona le caselle. Importa JSON accetta più file. Recupera deck iniziali ripristina solo quelli assenti. Puoi provare un mazzo contro la CPU.",
     "Vuoi modificare un mazzo iniziale conservando la versione originale.", ["Uso Salva copia", "Uso Salva deck sul mazzo aperto"], 0,
     "La copia riceve un identificativo distinto. Il recupero non sovrascrive i mazzi modificati."],
    ["Preparazione e Innate",
     "Si parte con cinque carte e 10 Ispirazione. Le Innate stabiliscono regole speciali per il mazzo. Se ne hai una da posizionare, gioca prima quella. Una carta normale giocata per prima può far perdere l’Innata.",
     "Ciascuno prepara il proprio lato senza vedere lo schieramento avversario. Nel gioco locale lo fate a turno. Trascina un Santo su una casella libera, poi scegli Termina turno. Le carte non giocate restano in mano. La moneta decide chi inizia il primo turno.",
     "Hai in mano un’Innata necessaria alla tua strategia e un Santo. Cosa giochi per prima?", ["L’Innata", "Il Santo"], 0,
     "L’Innata deve precedere le giocate normali della preparazione."],
    ["Pescata e Ispirazione",
     "All’inizio di un turno normale peschi fino a tre carte. La mano ne contiene al massimo otto. Le carte che non puoi pescare non vengono recuperate automaticamente dopo una giocata.",
     "Hai normalmente 10 Ispirazione per turno. Il costo base corrisponde alla Fede. Leggi il costo sulla carta in mano perché alcuni effetti lo modificano. Gioca dalla mano, attacca quando vuoi farlo e termina il turno quando sei pronto.",
     "Hai sei carte in mano prima della pescata normale. Quante ne peschi?", ["Tre", "Due", "Una"], 1,
     "Con due carte arrivi a otto. La terza resta nel Reliquiario."],
    ["Schieramento",
     "Il tuo territorio è in basso. Ci sono tre colonne, ciascuna con Attacco davanti e Difesa dietro. Trascina un Santo dalla mano a una posizione libera evidenziata. Se la prima linea cade, la riserva nella stessa colonna avanza.",
     "La Forza determina il danno. La Fede corrente indica quanto danno può ancora sostenere il Santo. Quando viene sconfitto, il proprietario riceve Peccato pari alla Fede iniziale, salvo effetti speciali.",
     "Un Santo con 7 Fede iniziale e 2 rimasta viene sconfitto. Quanto Peccato ricevi?", ["2", "7", "0"], 1,
     "Per il Peccato si usa la Fede iniziale anche dopo cure o danni."],
    ["Attacchi e danni",
     "Trascina un Santo pronto dalla prima linea su un bersaglio avversario evidenziato. Normalmente ogni Santo attacca una volta per turno. Alcuni effetti permettono attacchi dalla Difesa o cambiano le regole del combattimento.",
     "Se non ci sono Santi avversari, trascina verso la zona di attacco diretto. La Forza diventa Peccato per l’avversario. Se ci sono difensori, controlla prima quali possono avanzare.",
     "L’avversario ha 94 Peccato e nessun Santo. Hai un attaccante da 6 Forza.", ["Attacco direttamente per vincere", "Devo prima distruggere tutti gli Artefatti"], 0,
     "Senza altri effetti, 94 + 6 raggiunge la soglia di sconfitta."],
    ["Artefatti ed Edifici",
     "Ci sono quattro spazi Artefatto e uno per l’Edificio. Gli Artefatti restano sul campo secondo il loro testo. Quando tutti e quattro gli spazi sono occupati puoi sostituirne uno. Un Edificio deve essere distrutto prima di poterne giocare un altro.",
     "Fai clic su una carta per leggerne l’effetto. Il bordo verde indica un’attivazione disponibile. Usa il tasto destro e Attiva effetto. Un effetto passivo agisce automaticamente finché valgono le sue condizioni.",
     "Hai tre Artefatti e vuoi giocarne un quarto.", ["Sostituisco il primo", "Uso lo spazio libero"], 1,
     "La sostituzione è prevista soltanto quando tutti gli spazi sono pieni."],
    ["Effetti e bersagli",
     "Benedizioni e Maledizioni normalmente non costano Ispirazione. Le prime aiutano, le seconde ostacolano. Alcune si equipaggiano a un Santo. Leggi chi può essere bersagliato e quante carte devi scegliere.",
     "Usa il tasto destro sulla carta in mano. Se compare una scelta, seleziona i bersagli richiesti e conferma. Un effetto può richiedere più passaggi. Controlla ogni volta il testo sopra le opzioni e le immunità.",
     "Cura Rapida dà +3 Fede a due tuoi Santi. Quale scelta funziona?", ["Lo stesso Santo due volte", "Un alleato e un nemico", "Due alleati distinti"], 2,
     "Servono due tuoi Santi diversi. Con un solo alleato manca un bersaglio."],
    ["Risposte e catena",
     "Il regolamento permette risposte anche nel turno avversario. Nel gioco digitale attiva Catena per ricevere le finestre di risposta disponibili. Quando hai la priorità, usa una rapida in mano oppure passa. Con Catena disattivata rinunci alle finestre facoltative.",
     "Auto salta le carte per cui il motore segnala che manca un bersaglio valido. Scegli una carta dalla barra delle risposte o premi Spazio per passare. Dopo una risposta la priorità può cambiare. Quando tutti passano di seguito la catena si chiude. Una scelta obbligatoria di un effetto può comparire anche con Catena disattivata.",
     "Vuoi conservare la carta rapida per dopo ma ricevere ancora le prossime richieste.", ["Passo questa volta", "Disattivo la catena"], 0,
     "Passare cede la priorità attuale senza cambiare la preferenza."],
    ["Token e zone",
     "Il Reliquiario Bianco è la riserva di Token evocati dagli effetti. Il regolamento cartaceo prevede cinque copie per ogni Token evocabile. Nel gioco digitale la riserva è gestita dal motore. I Token non vanno aggiunti dal catalogo.",
     "Un Token sconfitto non aggiunge Peccato per la sua Fede. Cimitero e Scomunicate sono zone distinte. Un effetto che recupera dal Cimitero non recupera automaticamente una carta scomunicata. Usa i pulsanti accanto alle linee per consultare le zone.",
     "Un Token da 4 Fede viene sconfitto senza altri effetti. Quanto Peccato aggiungi?", ["4", "0"], 1,
     "La sconfitta di un Token è un’eccezione alla regola dei Santi."],
    ["Prova finale",
     "Hai 98 Peccato. L’avversario ha un Santo in prima linea e un secondo dietro. Hai 10 Ispirazione e due Santi in mano da 6 e 4. Puoi schierarli entrambi su caselle libere se non ci sono altri vincoli.",
     "Ora immagina di eliminare il Santo davanti. Prima di scegliere il prossimo attacco osserva il campo aggiornato. In una partita reale puoi riaprire la guida dalla pausa con Esc.",
     "La riserva avversaria è appena avanzata. Puoi attaccare direttamente?", ["Sì, perché ho eliminato il primo Santo", "No, c’è ancora un Santo"], 1,
     "Controlla la formazione dopo ogni effetto. Ora prova una partita contro la CPU o crea uno scenario nel Campo di prova."]
  ];
  const coaching = document.createElement("section");
  coaching.id = "coaching";
  coaching.hidden = true;
  coaching.innerHTML = `<small class="eyebrow">PROVA PRATICA</small><p role="status"></p>
    <button class="button button-quiet" id="restart-practice">Riprova</button>
    <button class="button button-primary" id="exit-practice">Esci</button>`;
  $(".inspector").prepend(coaching);
  async function practice() {
    try {
      const result = await api("/api/test-game", {
        mode:"ai", initial_draw:false, active_player:0,
        players:[
          {name:"Allievo", hand:["Guerriero Santificato","Preghiera"],deck:["Sif"],sin:5},
          {name:"Custode",deck:["Sif"],sin:97}
        ]
      });
      if (!result.ok) throw new Error(result.message);
      if (book.open) { launching = true; book.close(); }
      matchArchive.stop();
      clearInteractionState();
      ui.state = null;
      ui.selectedUid = null;
      coaching.hidden = false;
      render(result);
    } catch (error) {
      if (book.open) $("#lesson").textContent = error.message;
      else setMessage(error.message, true);
    }
  }
  $("#restart-practice").onclick = practice;
  const menu = $("#practice-menu");
  const success = game => game.winner === 0 && game.players[0].sin === 0;
  window.practiceMenu = game => {
    menu.querySelector("h2").textContent = game.winner == null ? "Prova in pausa" :
      success(game) ? "Prova superata" : "Prova da ripetere";
    menu.querySelector("p").textContent = coaching.querySelector("p").textContent;
    if (!menu.open) menu.showModal();
  };
  $("#practice-retry").onclick = () => { menu.close(); practice(); };
  $("#practice-back").onclick = $("#exit-practice").onclick = () => {
    menu.close();
    clearTimeout(ui.aiTimer);
    clearInteractionState();
    hideGameScreen();
    coaching.hidden = true;
    ui.state = null;
    draw();
    book.showModal();
  };
  window.updatePractice = game => {
    if (coaching.hidden) return;
    const player = game.players[0];
    const hint = coaching.querySelector("p");
    if (game.winner != null) {
      if (success(game)) mark(fields, fieldKey);
      hint.textContent = success(game) ? "Prova superata! Hai rimosso 5 Peccato e vinto con 3 danni diretti." :
        "Prova a vincere dopo aver rimosso tutto il tuo Peccato con Preghiera.";
    } else if (game.turn !== 1 || player.defense.some(Boolean)) {
      hint.textContent = "Riprova e schiera il Guerriero in Attacco. Non terminare il turno.";
    } else if (!player.attack.some(Boolean)) {
      hint.textContent = "1 / 3 · Trascina Guerriero Santificato dalla mano in una casella Attacco. Costa 5 dei tuoi 10 punti.";
    } else if (player.sin) {
      hint.textContent = game.chain.active ? "2 / 3 · Seleziona Preghiera nella barra delle risposte. Rimuovi i tuoi 5 punti Peccato." :
        "2 / 3 · Clic destro su Preghiera, poi Gioca carta. Rimuovi i tuoi 5 punti Peccato.";
    } else {
      hint.textContent = "3 / 3 · Trascina il Guerriero sulla zona di attacco diretto in alto. Con 3 Forza porti il Custode da 97 a 100.";
    }
  };
  let launching = false;
  const book = $("#help-dialog");
  let tutorial = false, home = false, index = 0;
  const key = "holywar.lessons.v1";
  const fieldKey = "holywar.practice.v1";
  function readProgress(storageKey) {
    try { return new Set(JSON.parse(localStorage.getItem(storageKey) || "[]")); }
    catch { return new Set(); }
  }
  const questions = readProgress(key), fields = readProgress(fieldKey);
  const passed = new Set([...questions].filter(i => fields.has(i)));
  function mark(set, storageKey) {
    set.add(index);
    if (questions.has(index) && fields.has(index)) passed.add(index);
    try { localStorage.setItem(storageKey, JSON.stringify([...set])); } catch {}
  }
  let stopDemo = () => {};
  const search = $("#book-search");
  function filterChapters() {
    const query = search.value.toLocaleLowerCase("it").trim();
    const buttons = [...$("#chapters").children];
    buttons.forEach((button,n) => {
      button.hidden = !chapters[n].join(" ").toLocaleLowerCase("it").includes(query);
    });
    $("#no-results").hidden = buttons.some(b => !b.hidden);
  }
  search.oninput = filterChapters;
  search.onkeydown = event => {
    if (event.key === "Enter") {
      $("#chapters button:not([hidden])")?.click();
      search.blur();
    }
  };
  function draw() {
    stopDemo();
    const [title, intro, details, question, answers, right, reason] = chapters[index];
    $("#book-title").textContent = tutorial ? "Tutorial" : "Guida di gioco";
    $("#chapters").replaceChildren(...chapters.map(([name], n) => {
      const button = document.createElement("button");
      button.className = "button button-quiet";
      button.textContent = (tutorial && passed.has(n) ? "✓ " : (n+1) + " · ") + name;
      button.setAttribute("aria-current", n === index);
      button.onclick = () => { index = n; draw(); };
      return button;
    }));
    filterChapters();
    const pane = $("#lesson");
    pane.innerHTML = `<small class="eyebrow">${tutorial ? passed.size + " / " + chapters.length + " COMPLETATI" : "CAPITOLO " + (index + 1)}</small>
      ${tutorial ? '<progress max="' + chapters.length + '" value="' + passed.size + '"></progress>' : ""}
      <h3>${title}</h3><div id="demonstration"></div>
      <section class="rule-text"><p>${intro}</p><p>${details}</p></section>
      <section class="exercise" ${tutorial ? "" : "hidden"}><strong>${question}</strong><div id="choices"></div><p role="status"></p></section>
      <button class="button button-quiet" id="previous">Precedente</button>
      <button class="button button-primary" id="next"></button>`;
    stopDemo = mountDemonstration($("#demonstration"), index, tutorial);
    if (tutorial) {
      const play = document.createElement("button");
      play.className = "button button-primary";
      play.textContent = fields.has(index) ? "✓ Prova sul campo" : "Prova sul campo";
      if (questions.has(index)) pane.querySelector("[role=status]").textContent = "✓ Risposta corretta. " + reason;
      play.onclick = practice;
      pane.append(play);
    }
    const next = $("#next");
    next.textContent = index < chapters.length-1 ? "Capitolo successivo" : "Torna al menu";
    next.disabled = tutorial && !passed.has(index);
    $("#previous").disabled = index === 0;
    $("#previous").onclick = () => { index--; draw(); };
    next.onclick = () => {
      if (index < chapters.length-1) { index++; draw(); } else book.close();
    };
    answers.forEach((text, n) => {
      const button = document.createElement("button");
      button.className = "button button-quiet";
      button.textContent = text;
      button.onclick = () => {
        const status = pane.querySelector("[role=status]");
        status.className = n === right ? "correct" : "retry";
        status.textContent = (n === right ? "Esatto. " : "Riprova. ") + reason;
        if (n !== right) return;
        mark(questions, key);
        if (!passed.has(index)) {
          status.textContent += " Ora supera la prova sul campo.";
          return;
        }
        $("#chapters").children[index].textContent = "✓ " + title;
        pane.querySelector("progress").value = passed.size;
        pane.querySelector(".eyebrow").textContent = passed.size + " / " + chapters.length + " COMPLETATI";
        next.disabled = false;
        const result = $("#lesson [role=status]");
        result.className = "correct";
        result.textContent = (passed.size === chapters.length ? "Tutorial completato! " : "Esatto. ") + reason;
        $("#next").focus();
      };
      $("#choices").append(button);
    });
  }
  function open(training, fromHome) {
    $("#reset-lessons").hidden = !training;
    search.hidden = training;
    search.value = "";
    home = fromHome;
    tutorial = training;
    index = training ? Math.max(0, chapters.findIndex((_, n) => !passed.has(n))) : 0;
    if (home) $("#main-menu-dialog").close();
    draw();
    book.showModal();
  }
  $("#reset-lessons").onclick = () => {
    if (!confirm("Azzerare i progressi di tutte le lezioni?")) return;
    try { localStorage.removeItem(key); localStorage.removeItem(fieldKey); }
    catch { alert("Impossibile cancellare i progressi locali."); return; }
    questions.clear(); fields.clear(); passed.clear();
    index = 0;
    draw();
  };
  $("#menu-guide").onclick = () => open(false, true);
  $("#menu-tutorial").onclick = () => open(true, true);
  $("#pause-help-button").onclick = () => { $("#pause-dialog").close(); open(false, false); };
  book.onclose = () => {
    stopDemo();
    if (launching) { launching = false; return; }
    if (home) openMainMenu();
    else openPause();
  };
})();