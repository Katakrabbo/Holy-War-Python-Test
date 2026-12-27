from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ruggito nel Labirinto"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if u and c.has("Minotauro del Labirinto", "a") and (c.count("a") == 1):
        n = c.count("S")
        c.buff(c.pool("S"), -c.force(c.pick("a")))
        c.sin(4 * max(0, n - c.count("S")))
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ruggito_nel_labirinto_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ruggito_nel_labirinto_play": on_play}
