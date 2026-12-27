from __future__ import annotations

CARD_NAME = """Jormungandr"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "play_cost_fixed": 10,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_enter_actions": [
        {
            "target": {
                "type": "cards_controlled_by_owner",
                "zone": "field",
                "owner": "opponent",
                "card_filter": {"card_type_in": ["santo", "token"]},
            },
            "effect": {"action": "decrease_faith", "amount": 2},
        }
    ],
    "on_activate_mode": "auto",
    "triggered_effects": [
        {
            "trigger": {"event": "on_this_card_attacks"},
            "target": {"type": "source_card"},
            "effect": {"action": "increase_faith", "amount": 3},
        },
    ],
    "on_play_actions": [],
}
