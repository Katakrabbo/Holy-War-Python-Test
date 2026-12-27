from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Distribuzione dell’amrita"


def when_require(c, value):
    return c.total("Nettare") >= 8 and bool(c.summon_candidates("hlg", "Vishnu"))


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.spend("Nettare", 8):
        return
    c.call("Vishnu", "hlg")
    c.buff(c.pool("s"), 5, 5)
    c.mem["protected"] = c.e.state.turn_number + 1
    c.flags.setdefault("lingering", []).append(u)
    c.ban(u)


def when_prevent(c, value):
    x = c.x
    if c.mine and c.data["cause"] == "battle" and (c.mem.get("protected", -1) >= c.e.state.turn_number):
        return c.save(x)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_distribuzione_dellamrita_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_distribuzione_dellamrita_play": on_play}
RULE_HOOKS = {"listen:require": when_require, "listen:prevent": when_prevent}
