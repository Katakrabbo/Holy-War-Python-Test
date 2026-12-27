from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Remo di frassino"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if (
        c.send(u)
        and (a := c.call("Argonauta", "h", "defense"))
        and c.has("Argo, nave parlante")
        and c.ask()
    ):
        c.swap(c.pick("a"), a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_remo_di_frassino_activate"}}
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_remo_di_frassino_activate": on_activate}
