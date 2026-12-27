from __future__ import annotations

CARD_NAME = """Corruzione"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [
    ],
    "on_play_actions": [
        {
            "effect": {
                "action" : "inflict_sin",
                "amount": 5,
                "target_player": "opponent",
            },
        },
    ],
}

