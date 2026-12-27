from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Teseo"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.once(shared=True):
        return
    a = c.pick("sS", lambda v: c.force(v) > c.force(u), True)
    if c.destroy(a) and c.name(a) == "Minotauro del Labirinto":
        c.buff(u, 0, 8)
        c.ask() and c.call("Filo di Arianna", "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [{"target": {"type": "source_card"}, "effect": {"action": "resolve_teseo_enter"}}],
}
ACTION_HANDLERS = {"resolve_teseo_enter": on_enter}
