from __future__ import annotations

CARD_NAME = "Giudizio delle Otto Tracce"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "auto",
    "triggered_effects": [],
    "play_requirements": {"all_of": [
        {"controller_has_cards": {"owner": "me", "zones": ["field","hand","graveyard"],
                                  "card_filter": {"name_contains": "ba xian"}}},
        {"controller_has_cards": {"owner": "opponent", "zone": "field"}},
    ]},
    "on_play_actions": [
        {
            "effect": {
                "action": "store_distinct_count",
                "flag": "gd8_max_targets",
                "requirement": {
                    "zones": ["hand", "field", "graveyard"],
                    "owner": "me",
                    "card_filter": {"name_contains": "ba xian", "card_type_in": ["santo", "token"]},
                },
            }
        },
        {
            "target": {
                "type": "cards_controlled_by_owner",
                "zone": "field",
                "owner": "opponent",
                "card_filter": {"card_type_in": ["santo", "token", "artefatto", "edificio"]},
            },
            "effect": {"action": "choose_targets", "min_targets": 8, "max_targets": 8, "flag": "gd8_max_targets"},
        },
        {
            "condition": {"selected_target_exists": True},
            "target": {"type": "selected_targets"},
            "effect": {"action": "destroy_card", "store_as": "gd8_destroyed_count"},
        },
        {"condition": {"selected_target_exists": True}, "effect": {"action": "inflict_sin_from_flag_scaled", "flag": "gd8_destroyed_count", "amount": 5, "target_player": "opponent"}},
        {"condition": {"selected_target_exists": True}, "effect": {"action": "remove_sin_from_flag_scaled", "flag": "gd8_destroyed_count", "amount": 3, "target_player": "me"}},
    ],
}
