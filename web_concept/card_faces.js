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
