from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Dopo il Ragnarok"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Ragnarok", "g") and (not c.pool("s")):
        c.summon_many(c.many("g", 2, lambda a: c.iscard(a, "S") and c.rarity(a) <= 7, True), exhaust=True)
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_dopo_il_ragnarok_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_dopo_il_ragnarok_play": on_play}
