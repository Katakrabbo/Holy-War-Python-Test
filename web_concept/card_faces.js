// Original engraved emblems. All cards use the same frame and stat positions.
const cardEmblems = {
  saint: '<path d="M37 45 9 23l7 21 21 9-17-2 9 10 12-1m22-15 28-22-7 21-21 9 17-2-9 10-12-1"/><path d="M50 10 44 26l4 38h4l4-38zM33 59l17 6 17-6-4 9H37zM50 68v16M46 81l4 7 4-7z"/>',
  artifact: '<path d="m50 12 26 24-26 48-26-48zM24 36h52M50 12 39 36l11 48 11-48zM17 56l10 19 23 14 23-14 10-19"/>',
  building: '<path d="M13 81h74M19 75h62M25 69h50M19 38l31-22 31 22zM20 44h60M28 44v25m8-25v25m28-25v25m8-25v25M44 69V55l6-6 6 6v14"/><circle cx="50" cy="29" r="3"/>',
  blessing: '<circle cx="50" cy="50" r="19"/><path d="m50 13 6 25 19-13-13 19 25 6-25 6 13 19-19-13-6 25-6-25-19 13 13-19-25-6 25-6-13-19 19 13z"/><circle cx="50" cy="50" r="7"/>',
  curse: '<path d="M60 17a34 34 0 1 0 23 49A33 33 0 0 1 60 17zM66 25l4 11 11 4-11 4-4 11-4-11-11-4 11-4zM30 48l6 12 9 6"/>',
  innate: '<path d="M10 50Q50 4 90 50 50 96 10 50Z M50 32l10 18-10 18-10-18zM50 9v12M50 79v12"/>'
};

function crestFor(theme) {
  return `<svg class="crest" viewBox="0 0 100 100" aria-hidden="true" fill="none" stroke="currentColor"
    stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round">
    <g opacity=".42" stroke-width="1"><circle cx="50" cy="50" r="45"/>
    <circle cx="50" cy="50" r="41" stroke-dasharray="1 4"/>
    <path d="M0 50h10M90 50h10M50 0v8M50 92v8"/></g>${cardEmblems[theme]}</svg>`;
}

function cardRank(card) {
  const rank = String(card.crosses ?? "").trim().toLowerCase();
  if (rank === "white") return '<span class="cross-rank white-rank" aria-label="Croce bianca">✝</span>';
  if (!/^[0-9]+$/.test(rank)) return "";
  return `<span class="cross-rank" aria-label="${rank} ${rank === "1" ? "croce" : "croci"}">✝ ${rank}</span>`;
}

// Compact silhouettes for the deck lists, indexed by expansion.
const deckFaithMarks = {
  "CRI-1": ["Cristianesimo", "#ffe1a3", "M12 2v20M5 9h14"],
  "NOR-1": ["Mitologia Norrena", "#99dafa", "M10 10V3h4v7l7 2v7l-9 3-9-3v-7zM4 16h16M9 4h6"],
  "ANI-1": ["Animismo", "#88e1ad", "M12 22V10M12 18Q2 18 2 7q10 1 10 11ZM12 14Q12 4 22 2q0 11-10 12Z"],
  "EGI-1": ["Egiziane", "#ffbb74", "M12 11C-2-1 26-1 12 11ZM12 11v11M4 11h16"],
  "PHD-1": ["Ph-DakGaph", "#d0aaff", "M2 9Q12-3 22 9Q12 21 2 9ZM12 6a3 3 0 1 0 .01 0M6 13C8 20 1 15 2 21M10 15C11 19 6 19 8 22M14 15C13 20 19 18 16 22M18 13C16 20 24 15 22 21"],
  "MAY-1": ["Ombre Maya", "#66eac6", "M2 21v-4h3v-5h3V8h1V3h6v5h1v4h3v5h3v4ZM9 8h6M10 21l2-9 2 9"],
  "TAO-1": ["Taoismo", "#e6eaff", "M12 2a10 10 0 1 0 .01 0M12 2a5 5 0 0 1 0 10 5 5 0 0 0 0 10M12 7h.1M12 17h.1"],
  "GRE-1": ["Mitologia Greca", "#8db4ff", "M2 9l10-6 10 6ZM5 12v6m5-6v6m4-6v6m5-6v6M2 21h20"],
  "SHI-1": ["Shintoismo", "#ff9287", "M2 4q10 3 20 0M3 11h18M7 6 5 21M17 6l2 15M12 6v5"],
  "MES-1": ["Mitologia Mesopotamica", "#ffce67", "M12 1l2 7 6-4-4 6 7 2-7 2 4 6-6-4-2 7-2-7-6 4 4-6-7-2 7-2-4-6 6 4Z"],
  "IND-1": ["Induismo", "#ffa46b", "M12 20Q2 13 12 2q10 11 0 18ZM8 10 2 7q0 13 10 13T22 7l-6 3M5 22h14"],
  "NEU-1": ["Neutre", "#b8c5cc", "M12 4l8 8-8 8-8-8Z"]
};

const deckFaithByName = new Map(Object.values(deckFaithMarks).map(mark => [mark[0], mark]));

function deckFaithIcon(religionOrExpansion) {
  const [name, color, path] = deckFaithByName.get(religionOrExpansion) ||
    deckFaithMarks[religionOrExpansion] || deckFaithMarks["NEU-1"];
  const icon = document.createElement("span");
  icon.className = "deck-faith-icon";
  icon.dataset.tip = name;
  icon.style.color = color;
  icon.innerHTML = `<svg viewBox="0 0 24 24" role="img" aria-label="${name}" fill="none"
    stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <path d="${path}"/></svg>`;
  return icon;
}

function addCounterBadges(button, card) {
  const entries = Object.entries(card.counters || {}).filter(([, count]) => count > 0);
  if (!entries.length) return;
  const stack = document.createElement("span");
  stack.className = "card-counters";
  for (const [kind, count] of entries) {
    const badge = document.createElement("span");
    badge.className = "card-counter";
    badge.textContent = entries.length > 1 ? kind.slice(0, 2) + " " + count : String(count);
    badge.setAttribute("aria-label", kind + ": " + count);
    stack.append(badge);
  }
  button.append(stack);
}

function fillCardFace(button, card, inHand = false) {
  const theme = cardTheme(card.type);
  button.classList.add("duel-card", theme);
  const title = document.createElement("strong");
  title.textContent = card.name;
  fitCardName(title);
  if (inHand) {
    const header = document.createElement("small");
    header.className = "card-rank";
    header.innerHTML = '<i class="inspiration-symbol" aria-hidden="true"></i>';
    header.append(String(card.cost ?? 0));
    header.insertAdjacentHTML("beforeend", cardRank(card));
    button.append(header);
  }
  const seal = document.createElement("div");
  seal.className = "face-seal";
  seal.innerHTML = crestFor(theme) + (inHand ? "" : cardRank(card));
  const footer = document.createElement("div");
  footer.className = "face-values";
  for (const [label, symbol, value] of [["Forza","✦",card.strength],["Fede","◈",card.faith]]) {
    if (value == null) continue;
    const stat = document.createElement("span");
    stat.setAttribute("aria-label", label + " " + value);
    stat.textContent = symbol + " " + value;
    describeStat(stat,card,label === "Forza" ? "strength" : "faith");
    footer.append(stat);
  }
  if (!footer.childElementCount) footer.textContent = card.expansion || "";
  button.append(seal, title, footer);
  if (!inHand) addCounterBadges(button, card);
}
