from __future__ import annotations

CARD_NAME = "Pietra Bianca"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "guided",
    "triggered_effects": [],
    #rimuove al momento il peccato pari all'attacco iniziale del santo... fixxare
    "on_play_actions": [
        {
            "target": {
                "type": "selected_target",
                "zone": "field",
                "owner": "me",
                "card_filter": {
                    "card_type_in": ["santo"],
                },
                "min_targets": 1,
                "max_targets": 1,
            },
            "effect": {
                "action": "remove_sin_equal_to_target_strength",
                "target_player": "me",
            },
        },
    ],
}