from __future__ import annotations

from holywar.effects.card_scripts.hand_choices import discard_one

CARD_NAME = "Debito degli Eccessi"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "guided",
    "triggered_effects": [],
    "on_play_actions": [
        *discard_one("opponent"),
        {"effect": {"action": "draw_cards", "amount": 1, "target_player": "opponent"}},
    ],
}
