from __future__ import annotations

CARD_NAME = 'Rituale Sepolcrale'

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
                "zone": "graveyard",
                "owner": "me",
                "card_filter": {"card_type_in": ["santo"]},
                "min_targets": 1,
                "max_targets": 1,
            },
            "effect": {"action": "move_to_hand"},
        },
        {
            "target": {"type": "cards_controlled_by_owner", "zone": "hand", "owner": "me"},
            "effect": {"action": "choose_targets", "min_targets": 1, "max_targets": 1,
                       "target_player": "me", "choice_prompt": "Scegli una carta dalla mano da mandare al cimitero."},
        },
        {"target": {"type": "selected_targets"}, "effect": {"action": "send_to_graveyard"}},
    ],
}
