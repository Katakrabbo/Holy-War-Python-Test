from __future__ import annotations

CARD_NAME = """Paladino della Fede"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "optional_enter": True,
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {
            "effect": {"action": "swap_attack_defense"},
        }
    ],
}
