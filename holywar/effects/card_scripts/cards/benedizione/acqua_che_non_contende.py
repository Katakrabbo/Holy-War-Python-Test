from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Acqua che non contende"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.equip(c.pick("s"))


def when_battle_damage(c, value):
    u = c.u
    if c.host(u) == c.data["target"]:
        return max(0, value - 4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_acqua_che_non_contende_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_acqua_che_non_contende_play": on_play}
RULE_HOOKS = {"listen:battle_damage": when_battle_damage}
