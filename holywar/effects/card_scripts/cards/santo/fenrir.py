from __future__ import annotations

CARD_NAME = """Fenrir"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "play_cost_fixed": 8,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [
        {
            "trigger": {"event": "on_this_card_attacks", "condition": {"payload_target_slot_is_set": True}},
            "target": {"type": "source_card"},
            "effect": {"action": "increase_strength", "amount": 2},
        },
    ],
    "on_play_actions": [],
}
