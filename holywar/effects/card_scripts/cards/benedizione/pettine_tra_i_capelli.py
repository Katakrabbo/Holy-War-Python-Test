from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Pettine tra i capelli"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("Kushinada-hime")
    if c.has(["Ashinazuchi", "Tenazuchi"]):
        c.call("Pettine di bambù", "l")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_pettine_tra_i_capelli_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_pettine_tra_i_capelli_play": on_play}
