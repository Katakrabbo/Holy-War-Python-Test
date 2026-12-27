from __future__ import annotations

CARD_NAME = "Pkad-nok'ljep"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_requirements": {
        "my_saints_lt_opponent": True,
    },
    "triggered_effects": [],
    "on_play_actions": [
        {
            "effect": {
                "action": "draw_cards",
                "amount": 1,
                "target_player": "me",
            }
        }
    ],
}