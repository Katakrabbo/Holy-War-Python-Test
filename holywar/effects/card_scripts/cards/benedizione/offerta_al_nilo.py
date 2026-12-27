from __future__ import annotations

CARD_NAME = "Offerta al Nilo"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "guided",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {
                "type": "selected_target",
                "zone": "hand",
                "owner": "me",
                "min_targets": 1,
                "max_targets": 1,
            },
            "effect": {"action": "send_to_graveyard"},
        },
        {
            "target": {"type": "source_card"},
            "effect": {"action": "draw_cards", "amount": 2, "target_player": "me"},
        },
        {
            "condition": {"selected_target_card_type_in": ["santo"]},
            "target": {"type": "source_card"},
            "effect": {"action": "remove_sin", "amount": 3, "target_player": "me"},
        },
    ],
}
