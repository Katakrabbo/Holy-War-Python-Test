from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Spirito della morena"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    stones = c.choose_exactly("g", 2, "*Pietra", 'Scegli 2 carte con "Pietra" nel nome da rimettere nel reliquiario.')
    if stones:
        c.move_many(stones, "bottom")
        c.shuffle()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_spirito_della_morena_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_spirito_della_morena_enter": on_enter}
