from __future__ import annotations

CARD_NAME = "Sentiero dei Due Flussi"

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
            "effect": {"action": "remove_sin", "amount": 3, "target_player": "me"},
        },
        {
            "effect": {"action": "inflict_sin", "amount": 3, "target_player": "opponent"},
        },
    ],
}
