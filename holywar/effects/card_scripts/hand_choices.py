"""Resolve discards against the actual hand at this point in the effect."""


def discard_one(side, condition=None):
    return [
        {
            "condition": condition or {},
            "target": {"type": "cards_controlled_by_owner", "zone": "hand", "owner": side},
            "effect": {"action": "choose_targets", "target_player": side, "min_targets": 1,
                       "max_targets": 1, "choice_prompt": "Scegli una carta dalla mano da mandare al cimitero."},
        },
        {
            "condition": {"all_of": [condition or {}, {"selected_target_exists": True}]},
            "target": {"type": "selected_targets"},
            "effect": {"action": "send_to_graveyard"},
        },
    ]
