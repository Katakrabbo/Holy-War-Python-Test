from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Kagura delle campane"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("Campanelli suzu")
    if c.has("Ame no Uzume"):
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_kagura_delle_campane_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_kagura_delle_campane_play": on_play}
