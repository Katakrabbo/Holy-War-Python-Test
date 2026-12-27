from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Marduk, campione di Babilonia"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    n = len(c.move_many(c.many("r", 3, upto=True), "g"))
    c.buff(u, 0, 3 * len(c.move_many(c.many("F", n), "x")))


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
            "effect": {"action": "resolve_marduk_campione_di_babilonia_enter"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_marduk_campione_di_babilonia_enter": on_enter}
