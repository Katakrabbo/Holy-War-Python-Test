from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Santuario sul torrente"


def when_on_sin_removed(c, value):
    u = c.u
    if c.mine:
        c.add(u, "Purificazione", c.amount)


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has(["Izanagi", "Izanami di Yomi"], "hlg") and c.spend("Purificazione", 7, [u]):
        c.call(["Izanagi", "Izanami di Yomi"], "hlg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_santuario_sul_torrente_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_santuario_sul_torrente_activate": on_activate}


def can_activate(c, value):
    u = c.u
    return bool(c.has(["Izanagi", "Izanami di Yomi"], "hlg") and c.counters(u, "Purificazione") >= 7)


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:on_sin_removed": when_on_sin_removed}
