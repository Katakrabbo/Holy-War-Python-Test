from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Maschera del Kagura"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.once(shared=True):
        return
    if c.send(u):
        c.move_many(c.many("g", 2 if c.has("Ame no Uzume") else 1, "Kagura", True, True), "h")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_maschera_del_kagura_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_maschera_del_kagura_activate": on_activate}
