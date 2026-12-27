from __future__ import annotations

from holywar.effects.card_scripts.hand_choices import discard_one

CARD_NAME = "Cielo e Abisso"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "guided",
    "triggered_effects": [],
    "on_play_actions": [
        {"effect": {"action": "draw_cards", "amount": 2, "target_player": "me"}},
        *discard_one("me"),
        *discard_one("opponent"),
    ],
}
