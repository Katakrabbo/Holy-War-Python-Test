(() => {
  const panel = $("#catalogue");
  const list = panel.querySelector("nav");
  const details = panel.querySelector("aside");
  const search = panel.querySelector("input");
  const filters = [...panel.querySelectorAll("select")];
  const fields = ["religion", "card_type", "crosses"];
  let cards;

  function selectCard(card, row) {
    list.querySelector("[aria-current]")?.removeAttribute("aria-current");
    row.setAttribute("aria-current", "true");
    renderPreview($("#catalogue-preview"), {...card, type: card.card_type, cost: card.faith});
    details.querySelector("strong").textContent = [card.religion, card.expansion].filter(Boolean).join(" · ");
    details.querySelector("p").textContent = card.effect_text || "Nessun testo effetto.";
    details.scrollTop = 0;
  }

  function refresh() {
    if (!cards) return;
    const term = search.value.trim().toLocaleLowerCase("it");
    const results = cards.filter(card =>
      filters.every((filter, i) => !filter.value || filter.value === card[fields[i]]) &&
      [card.name, card.effect_text, ...card.aliases].join(" ").toLocaleLowerCase("it").includes(term));
    panel.querySelector("output").textContent = results.length + " / " + cards.length + " carte";
    list.replaceChildren();
    details.hidden = !results.length;
    if (!results.length) list.textContent = "Nessuna carta trovata. Prova ad azzerare i filtri.";
    for (const card of results) {
      const row = document.createElement("button");
      row.className = "button button-quiet";
      for (const value of [card.name, card.card_type, card.religion, card.crosses]) {
        const cell = document.createElement("span");
        cell.textContent = value;
        row.append(cell);
      }
      row.onclick = () => selectCard(card, row);
      list.append(row);
    }
    list.scrollTop = 0;
    if (results.length) selectCard(results[0], list.firstChild);
  }

  panel.querySelector(".catalogue-filters").oninput = refresh;
  panel.querySelector(".catalogue-filters button").onclick = () => {
    for (const input of [search, ...filters]) input.value = "";
    refresh();
    search.focus();
  };
  list.onkeydown = event => {
    if (!["ArrowDown", "ArrowUp"].includes(event.key)) return;
    event.preventDefault();
    const row = event.key === "ArrowDown" ? event.target.nextElementSibling : event.target.previousElementSibling;
    row?.focus();
    row?.click();
  };
  panel.onclose = openMainMenu;
  $("#menu-catalogue").onclick = async () => {
    $("#main-menu-dialog").close();
    panel.showModal();
    search.focus();
    if (cards) return;
    list.textContent = "Caricamento…";
    details.hidden = true;
    try {
      cards = (await api("/api/test-editor")).cards;
      filters.forEach((filter, i) => {
        const values = new Set(cards.map(card => card[fields[i]]).filter(Boolean));
        for (const value of [...values].sort(i === 2 ? (a,b) => String(a).localeCompare(String(b), "it", {numeric:true}) : undefined)) filter.add(new Option(i === 2 ? "Croci " + value : value, value));
      });
      refresh();
    } catch (error) {
      list.textContent = error.message;
    }
  };
})();
