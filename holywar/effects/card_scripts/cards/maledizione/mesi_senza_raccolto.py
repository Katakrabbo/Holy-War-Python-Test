from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Mesi senza raccolto"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Persefone", "g"):
        c.destroy_all(c.pool("R"))
        c.ban(u)
        c.flags.setdefault("lingering", []).append(u)


def when_draw_count(c, value):
    if not c.mine and c.has("Persefone", "g"):
        return max(0, value - 1)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_mesi_senza_raccolto_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_mesi_senza_raccolto_play": on_play}
RULE_HOOKS = {"listen:draw_count": when_draw_count}
