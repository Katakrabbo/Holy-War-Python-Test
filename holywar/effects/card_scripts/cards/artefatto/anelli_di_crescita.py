from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Anelli di crescita"


def when_on_turn_start(c, value):
    u = c.u
    if not c.mine:
        return
    if c.has("*Albero"):
        c.add(u, "Crescita")


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.counters(u, "Crescita") >= 6 and c.ask("Spendere 6 segnalini per cercare un Albero?"):
        c.spend("Crescita", 6, [u])
        c.search("*Albero")
    elif c.spend("Crescita", 2, [u]):
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_anelli_di_crescita_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_anelli_di_crescita_activate": on_activate}


def can_activate(c, value):
    u = c.u
    return bool(c.counters(u, "Crescita") >= 2)


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:on_turn_start": when_on_turn_start}
