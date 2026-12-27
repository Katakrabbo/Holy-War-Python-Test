from __future__ import annotations

CARD_NAME = 'Proibizione Cristiana'

SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "saint",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "guided",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {
                "type": "selected_target",
                "zone": "field",
                "owner": "any",
                "card_filter": {"card_type_in": ["santo"]},
                "min_targets": 1,
                "max_targets": 1,
            },
            "effect": {"action": "cancel_current_event"},
        },
    ],
}
