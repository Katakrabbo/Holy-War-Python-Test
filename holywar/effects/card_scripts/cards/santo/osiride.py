from __future__ import annotations

CARD_NAME = """Osiride"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "play_cost_fixed": 10,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_enter_actions": [{"effect": {"action": "remove_sin", "amount": 4, "target_player": "me"}}],
    "on_activate_mode": "auto",
    "battle_excommunicate_on_lethal": True,
    "triggered_effects": [],
    "on_play_actions": [],
}
