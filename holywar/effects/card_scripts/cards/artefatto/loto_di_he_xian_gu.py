from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Loto di He Xian'gu"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if len(c.p.hand) == len(c.q.hand):
        c.buff(c.pool("s", "Ba Xian"), 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_loto_di_he_xian_gu_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_loto_di_he_xian_gu_activate": on_activate}
