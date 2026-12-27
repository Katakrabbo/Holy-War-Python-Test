from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Risalita di Inanna"


def when_require(c, value):
    return c.distinct("g", "Porta del Kur") >= 3 and bool(c.summon_candidates("hg", "Inanna"))


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.distinct("g", "Porta del Kur") < 3:
        return
    c.move_many(c.many("g", 3, "Porta del Kur", True), "bottom")
    c.shuffle()
    c.call("Inanna")
    if c.has("Dumuzi") and c.ask() and c.send(c.pick("s", "Dumuzi")):
        c.call("Ereshkigal", "l")
    c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_risalita_di_inanna_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_risalita_di_inanna_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
