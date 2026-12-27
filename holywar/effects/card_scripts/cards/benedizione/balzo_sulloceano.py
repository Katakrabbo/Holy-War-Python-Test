from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Balzo sull’oceano"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    a = c.call("Vanara", "h", "defense")
    if a and c.ask():
        c.swap(c.pick("a"), a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_balzo_sulloceano_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_balzo_sulloceano_play": on_play}
