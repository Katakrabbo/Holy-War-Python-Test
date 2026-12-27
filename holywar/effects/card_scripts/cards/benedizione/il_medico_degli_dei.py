from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Il medico degli dèi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = c.number(min(4, c.total("Nettare")))
    if c.spend("Nettare", n):
        c.buff(c.pool("s"), 2 * n)
    if n == 4:
        c.call("Dhanvantari", "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_il_medico_degli_dei_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_il_medico_degli_dei_play": on_play}
