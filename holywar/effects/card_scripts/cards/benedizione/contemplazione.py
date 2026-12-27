from __future__ import annotations

CARD_NAME = "Contemplazione"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "condition": {"my_spent_inspiration_turn_gte": 8},
            "target": {"type": "source_card"},
            "effect": {"action": "add_temporary_inspiration", "amount": 1, "target_player": "me"},
        }
    ],
}
