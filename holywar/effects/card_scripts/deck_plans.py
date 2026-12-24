"""Conditional deck sequences. Only rank moves offered by the regular engine."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    plays: tuple[str, ...] = ()
    activations: tuple[str, ...] = ()
    value: int = 0


GOATS = {"Tanngnjostr", "Tanngrisnir"}
GIANTS = {"Fenrir", "Jormungandr"}
ALTAR = "Altare dei Sette Sigilli"
PYRAMIDS = ("Piramide: Cheope", "Piramide: Chefren", "Piramide: Micerino")


def plan_for(engine, side):
    """Rebuild the next steps after each action, including enemy interrupts.

    The bonus estimates future payoffs only. Immediate buffs, removals and
    damage are already counted by the board evaluator.
    """
    state = engine.state
    p = state.players[side]
    cards = state.instances

    def names(uids):
        return {cards[u].effect_name for u in uids if u}

    hand = names(p.hand)
    units = names(p.attack + p.defense)
    field = units | names(p.artifacts + [p.building])
    plays, activations = [], []
    value = 0

    # Egyptian resurrection. Iside can summon from hand without a discard setup.
    if {"Anubi", "Iside"} & (hand | field):
        if "Osiride" in names(p.graveyard):
            plays.extend(("Iside", "Anubi"))
            activations.append("Anubi")
            value += 45
        elif {"Iside", "Osiride"} <= hand and (p.attack + p.defense).count(None) >= 2:
            plays.append("Iside")
        elif "Seth" in hand and "Osiride" in names(p.deck):
            plays.append("Seth")
        elif "Osiride" in hand and units:
            plays.append("Ultima Offerta")

    # Nun converts subsequent draws into free plays. Do not value an empty deck.
    if "Nun" in field:
        plays.append("Ra")
        if p.deck and None in p.attack + p.defense:
            value += 65
    elif "Ra" in hand or p.deck:
        plays.append("Nun")
    built = sum(name in field for name in PYRAMIDS)
    if built == 3:
        plays.append("Sfinge")
        if p.deck:
            value += 24
    elif built or units:
        plays.extend(name for name in PYRAMIDS if name not in field)
        if built and hand.intersection(PYRAMIDS) - field:
            value += 18

    # Norse engines. Use a goat to prepare Thor's battle survival, and only
    # exchange Loki when there is a giant in hand.
    if hand & GIANTS:
        plays.append("Loki")
        activations.append("Loki")
    if "Thor" in field:
        plays.extend(("Megingjörð", "Mjolnir", "Tempesta di Asgard"))
        if names(p.graveyard) & GOATS:
            value += 36
        else:
            activations.extend(sorted(units & GOATS))
    elif "Thor" in hand:
        plays.append("Thor")
    if "Jordh" in units:
        value += 16 * sum(bool(u) for u in p.attack)
    if units:
        plays.extend(("Jordh", "Járngreipr", "Megingjörð"))

    # Build counters before spending the seals that depend on their thresholds.
    if ALTAR in field:
        from holywar.effects.runtime import runtime_cards

        seals = runtime_cards.get_player_counter(engine, side, "sigilli")
        value += min(7, seals) * 6
        if seals < 3:
            plays.extend(("Primo Sigillo", "Offerta ai Sigilli"))
        else:
            plays.extend(("Trombe del Giudizio", "Secondo Sigillo: Guerra"))
        if seals >= 5:
            plays.append("Quarto Sigillo: Morte")
    elif ALTAR in hand:
        plays.append(ALTAR)

    # Position-dependent engines. The strength aura itself is already scored.
    if "Enkidu" in units or "Gilgamesh" in units:
        for front, back in zip(p.attack, p.defense):
            if front and back and cards[back].effect_name == "Enkidu":
                value += 30 if cards[front].effect_name == "Gilgamesh" else 10
        if "Gilgamesh" in units and "Enkidu" in names(p.graveyard):
            value += 35
    if hand & {"Gilgamesh", "Enkidu"}:
        plays.extend(("Patto dei compagni", "Gilgamesh", "Enkidu"))

    if "Ponte verso Lanka" in field:
        plays.append("Hanuman, eroe Vanara")
        activations.append("Ponte verso Lanka")
    if "Hanuman, eroe Vanara" in names(p.defense) and "Ponte verso Lanka" in hand:
        value += 32
        plays.append("Ponte verso Lanka")
    if "Rama" in units:
        plays.extend(("Sita", "Freccia infallibile"))
        if "Sita" in units:
            value += 34

    # Recurring summons and sacrifice engines.
    if field & {"Demetra", "Ade"}:
        plays.extend(("Seme di melagrana", "Persefone"))
        activations.extend(("Ade", "Seme di melagrana", "Demetra"))
    elif "Seme di melagrana" in hand | field:
        plays.extend(("Demetra", "Ade"))
    if "Labirinto di Cnosso" in field and ("Minotauro del Labirinto" in hand or "Minotauro del Labirinto" in names(p.graveyard)):
        plays.append("Arianna")
        activations.append("Labirinto di Cnosso")
    if "Yamata no Orochi" in units:
        plays.append("Susanoo")
    elif "Susanoo" in hand:
        plays.append("Yamata no Orochi")
    if "Ya-ner" in units:
        for front, back in zip(p.attack, p.defense):
            if front and cards[front].effect_name == "Ya-ner" and not back:
                value += 28
                break
    if "Fiamma Primordiale" in field:
        plays.append("Incendio")
        fires = sum(bool(u) and cards[u].effect_name == "Incendio" for u in p.artifacts)
        value += 14 * min(3, fires)
    elif "Incendio" in field | hand:
        plays.append("Fiamma Primordiale")

    return Plan(tuple(n for n in plays if n in hand),
                tuple(n for n in activations if n in field), value)
