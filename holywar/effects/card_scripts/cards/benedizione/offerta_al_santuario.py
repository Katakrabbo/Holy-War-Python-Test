from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Offerta al santuario"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.send(c.pick("r")):
        c.search(["Kagura", "Misogi"])
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_offerta_al_santuario_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_offerta_al_santuario_play": on_play}
