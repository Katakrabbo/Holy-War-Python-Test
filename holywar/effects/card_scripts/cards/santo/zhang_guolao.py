from __future__ import annotations

CARD_NAME = "Zhang Guolao"

HAS_3_BAXIAN_FIELD = {
    "controller_has_cards": {
        "zones": ["field"],
        "owner": "me",
        "card_filter": {"name_contains": "ba xian", "card_type_in": ["santo", "token"]},
        "min_count": 3,
    }
}

HAS_BAXIAN_GRAVE = {
    "controller_has_cards": {
        "zones": ["graveyard"],
        "owner": "me",
        "card_filter": {"name_contains": "ba xian", "card_type_in": ["santo", "token"]},
        "min_count": 1,
    }
}

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "condition": {"all_of": [HAS_3_BAXIAN_FIELD, HAS_BAXIAN_GRAVE]},
            "effect": {"action": "choose_option", "choice_title": CARD_NAME,
                       "choice_prompt": "Dove vuoi portare il Ba Xian?",
                       "choice_options": [{"label": "In mano", "value": "hand"},
                                          {"label": "Sul terreno", "value": "summon"}]},
        },
        {
            "condition": HAS_BAXIAN_GRAVE,
            "target": {"type": "cards_controlled_by_owner", "zone": "graveyard", "owner": "me",
                       "card_filter": {"name_contains": "ba xian", "card_type_in": ["santo"]}},
            "effect": {"action": "choose_targets", "min_targets": 1, "max_targets": 1},
        },
        {
            "condition": {"all_of": [HAS_BAXIAN_GRAVE, {"selected_target_exists": True},
                          {"not": {"all_of": [HAS_3_BAXIAN_FIELD, {"selected_option_in": ["summon"]}]}}]},
            "target": {"type": "selected_target"},
            "effect": {"action": "move_to_hand"},
        },
        {
            "condition": {"all_of": [HAS_3_BAXIAN_FIELD, HAS_BAXIAN_GRAVE, {"selected_option_in": ["summon"]},
                                      {"selected_target_exists": True}]},
            "target": {"type": "selected_target"},
            "effect": {"action": "summon_target_to_field"},
        },
    ],
}
