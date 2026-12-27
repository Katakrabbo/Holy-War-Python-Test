from __future__ import annotations

CARD_NAME = 'Visione Celestiale'

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "play_requirements": {"opponent_saints_gte": 6},
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "draw_cards", "amount": 3, "target_player": "me"},
        },
    ],
}
