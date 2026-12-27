from __future__ import annotations

CARD_NAME = "Barriera Magica Celestiale"

SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "spell",
    "play_requirements": {"discard_for_response": True},
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "cancel_current_event"},
        },
        {
            "target": {"type": "source_card"},
            "effect": {"action": "move_source_to_zone", "to_zone": "relicario"},
        },
        {
            "target": {"type": "source_card"},
            "effect": {"action": "shuffle_deck", "target_player": "me"},
        },
    ],
}
