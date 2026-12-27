from __future__ import annotations

CARD_NAME = 'Giorno 1: Cieli e Terra'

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
                "zone": "deck",
                "owner": "me",
                "card_filter": {
                    "card_type_in": ["artefatto"],
                    "half_cost_lte_my_inspiration": True,
                },
                "min_targets": 1,
                "max_targets": 1,
            },
            "effect": {"action": "summon_target_to_field_pay_half_inspiration", "target_player": "me"},
        },
    ],
}
