from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ma'at, peso della verità"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.p.sin > c.q.sin:
        c.heal(c.base(c.ban(c.pick("g", "S"))))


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
            "effect": {"action": "resolve_ma_at_peso_della_verita_activate"},
        }
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_ma_at_peso_della_verita_activate": on_activate}
