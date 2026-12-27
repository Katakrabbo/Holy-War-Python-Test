from __future__ import annotations

CARD_NAME = "Barriera Magica"

SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "spell",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "cancel_current_event"},
        }
    ],
}
