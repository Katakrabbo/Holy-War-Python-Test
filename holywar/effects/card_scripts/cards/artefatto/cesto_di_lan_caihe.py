from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Cesto di Lan Caihe"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has(lambda a: c.iscard(a, "Ba Xian") and c.rarity(a) <= 5, "g") and c.bottom(c.pick("h", "A")):
        c.take(c.pick("g", lambda a: c.iscard(a, "Ba Xian") and c.rarity(a) <= 5))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_cesto_di_lan_caihe_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_cesto_di_lan_caihe_activate": on_activate}
