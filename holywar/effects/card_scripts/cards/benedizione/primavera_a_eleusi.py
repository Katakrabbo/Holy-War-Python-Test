from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Primavera a Eleusi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not (c.has("Demetra") and c.has("Persefone")):
        return
    n = len(c.move_many(c.many("g", 3, "Seme di melagrana", upto=True), "x"))
    c.destroy_all(c.many("F", n))
    c.draw(n)
    c.heal(5 * n)
    c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_primavera_a_eleusi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_primavera_a_eleusi_play": on_play}
