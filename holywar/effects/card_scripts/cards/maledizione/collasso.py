from __future__ import annotations

CARD_NAME = 'Collasso'

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "triggered_effects": [],
    "play_requirements": {
        "all_of": [
            {"controller_has_cards": {"owner": side, "zone": "building", "min_count": 1}}
            for side in ("me", "opponent")
        ]
    },
    "on_play_actions": [
        action
        for side in ("me", "opponent")
        for action in (
            {
                "target": {"type": "cards_controlled_by_owner", "zone": "field", "owner": side,
                           "card_filter": {"card_type_in": ["artefatto"]}},
                "effect": {"action": "choose_targets", "min_targets": 1, "max_targets": 1,
                           "target_player": side},
            },
            {"condition": {"selected_target_exists": True},
             "target": {"type": "selected_targets"}, "effect": {"action": "destroy_card"}},
        )
    ],
}
