from __future__ import annotations

CARD_NAME = "Pietre Pesanti"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "effect": {
                "action": "set_double_cost_next_turn",
                "amount": 1,
                "target_player": "opponent",
            },
        },
    ],
}
