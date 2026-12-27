from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Risate degli innumerevoli kami"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has(["Ame no Uzume", "Grotta celeste"]):
        c.split_search("Kagura")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_risate_degli_innumerevoli_kami_play"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_risate_degli_innumerevoli_kami_play": on_play}
