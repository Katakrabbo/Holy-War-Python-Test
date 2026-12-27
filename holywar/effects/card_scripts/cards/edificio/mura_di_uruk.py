from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Mura di Uruk"


def when_aura(c, value):
    x = c.x
    if c.mine and x in c.p.defense:
        return value + 4


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has(["Enkidu", "Gilgamesh"]):
        c.call("Gilgamesh" if c.has("Enkidu") else "Enkidu", "h")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_mura_di_uruk_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_mura_di_uruk_activate": on_activate}


def can_activate(c, value):
    return bool(
        (c.has("Enkidu") and c.has("Gilgamesh", "h")) or (c.has("Gilgamesh") and c.has("Enkidu", "h"))
    )


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:aura": when_aura}
