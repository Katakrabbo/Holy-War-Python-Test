from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ecate dei crocevia"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    a = c.search(["Persefone", "Demetra", "Ade"], "l", "g")
    if c.has("Fiaccole di Ecate"):
        c.summon(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ecate_dei_crocevia_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ecate_dei_crocevia_enter": on_enter}
