from __future__ import annotations

CARD_NAME = "Vescovo della Città Lucente"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {
            "target": {
                "type": "cards_controlled_by_owner",
                "zone": "field",
                "owner": "me",
                "card_filter": {
                    "card_type_in": ["santo", "token"],
                    "exclude_event_card": True,
                },
            },
            "effect": {"action": "increase_faith", "amount": 5},
        }
    ],
}
