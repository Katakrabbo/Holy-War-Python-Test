from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sahadeva, fratello Pandava"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    if c.has("Nakula, fratello Pandava"):
        c.draw(2)
        c.search("Pandava", "l", "g")
    else:
        c.search("Nakula, fratello Pandava")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sahadeva_fratello_pandava_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_sahadeva_fratello_pandava_enter": on_enter}
