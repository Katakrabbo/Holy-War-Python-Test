from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ame no Tajikarao"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    if c.has("Grotta celeste") and c.ask():
        c.search("Kagura", "l", "g")
    if c.distinct("g", "Kagura") >= 3:
        c.destroy_all(c.many("F", 2, upto=True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ame_no_tajikarao_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ame_no_tajikarao_enter": on_enter}
