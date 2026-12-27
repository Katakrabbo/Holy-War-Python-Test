from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Occhio di Ph"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.p.deck and c.ask("Scambiare " + c.name(c.p.deck[-1]) + " con l’ultima carta?"):
        c.p.deck[0], c.p.deck[-1] = (c.p.deck[-1], c.p.deck[0])


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_occhio_di_ph_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_occhio_di_ph_activate": on_activate}
