from __future__ import annotations

CARD_NAME = """Incendio"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}


def double_damage(c, value):
    if c.mine and c.name(c.x) == "Fiamma Primordiale":
        return value * 2


RULE_HOOKS = {"listen:retaliation_damage": double_damage}
