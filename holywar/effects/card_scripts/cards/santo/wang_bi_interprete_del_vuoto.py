from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Wang Bi, interprete del Vuoto"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if len(c.p.hand) < len(c.q.hand):
        c.mute(c.pick("R"), 1)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_wang_bi_interprete_del_vuoto_enter"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_wang_bi_interprete_del_vuoto_enter": on_enter}
