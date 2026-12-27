from __future__ import annotations

from holywar.effects.card_scripts.hand_choices import discard_one

CARD_NAME = "Tempio del Grande Equilibrio"

COST = 3
READY = {"source_counter_gte": {"key": "campana_counter", "amount": COST}}

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "counter_tag": "campana_counter",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "play_targeting": "none",
    "activate_targeting": "none",
    "triggered_effects": [
        {
            "trigger": {
                "event": "on_card_played",
                "frequency": "each_time",
                "condition": {"event_card_owner": "me", "event_card_type_in": ["benedizione", "maledizione"]},
            },
            "target": {"type": "source_card"},
            "effect": {"action": "add_source_counter", "flag": "campana_counter"},
        }
    ],
    "on_play_actions": [],
    "on_activate_actions": [
        {"condition": READY, "effect": {"action": "draw_cards", "amount": 1, "target_player": "me"}},
        *discard_one("opponent", READY),
        {"condition": READY, "target": {"type": "source_card"},
         "effect": {"action": "remove_source_counter", "flag": "campana_counter", "amount": COST}},
    ],
}
