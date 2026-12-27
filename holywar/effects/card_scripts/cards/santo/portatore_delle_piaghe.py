from __future__ import annotations

CARD_NAME = "Portatore delle Piaghe"

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "activate_once_per_turn": True,
    "play_targeting": "none",
    "activate_targeting": "none",
    "play_requirements": {
        "can_play_by_sacrificing": {
            "owner": "me",
            "zone": "hand",
            "zones": ["hand", "graveyard"],
            "count": 3,
            "card_filter": {
                "name_contains": "piaga",
            },
        },
        "choose_play_sacrifices_from_target": True,
        "can_play_without_inspiration_cost_if": {
            "controller_has_cards": {
                "owner": "me",
                "zone": "hand",
                "zones": ["hand", "graveyard"],
                "min_count": 3,
                "card_filter": {
                    "name_contains": "piaga",
                },
            }
        },
        "play_sacrifices_to_zone": "excommunicated",
        "play_sacrifices_no_sin_on_death": True,
        "controller_has_cards": {
            "owner": "me",
            "zone": "hand",
            "zones": ["hand", "graveyard"],
            "min_count": 3,
            "card_filter": {
                "name_contains": "piaga",
            },
        }
    },
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {
            "condition": {"turn_scope": "my"},
            "target": {"type": "source_card"},
            "effect": {
                "action": "choose_and_activate_effect",
                "target_player": "me",
                "choice_title": "Portatore delle Piaghe",
                "choice_prompt": "Scegli una carta Piaga (Benedizione/Maledizione) da cui copiare l'effetto.",
                "choice_options": [
                    {
                        "candidate_source": "initial_deck",
                        "zones": ["deck", "graveyard", "excommunicated"],
                        "name_contains": "piaga",
                        "card_type_in": ["benedizione", "maledizione"],
                    }
                ],
            },
        }
    ],
}


def protect_from_other_cards(c, value):
    if c.x == c.u and c.data.get("source") != c.u:
        return True


RULE_HOOKS = {"listen:protected": protect_from_other_cards}
