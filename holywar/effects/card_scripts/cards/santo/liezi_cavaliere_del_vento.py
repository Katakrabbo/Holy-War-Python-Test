from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Liezi, cavaliere del vento"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.take(c.pick("sS", lambda a: c.faith(a) <= 5))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_liezi_cavaliere_del_vento_activate"},
        }
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_liezi_cavaliere_del_vento_activate": on_activate}
