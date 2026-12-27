from __future__ import annotations

CARD_NAME = """Thor"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "strength_bonus_rules": [
        {"artifact_name": "Mjolnir", "self_bonus": 8},
        {"artifact_name": "Megingjörð", "self_bonus": 6},
    ],
    "battle_survival_mode": "excommunicate_card_from_graveyard",
    "battle_survival_names": ["Tanngnjostr", "Tanngrisnir"],
    "battle_survival_restore_faith": 4,
    "triggered_effects": [],
    "on_play_actions": [],
}

