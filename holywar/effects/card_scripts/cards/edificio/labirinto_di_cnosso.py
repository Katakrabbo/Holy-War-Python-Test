from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Labirinto di Cnosso"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Minotauro del Labirinto", "hg") and c.take(c.pick("s")):
        c.call("Minotauro del Labirinto")


def when_activation_block(c, value):
    x = c.x
    if not c.mine and x in c.q.defense and c.has("Minotauro del Labirinto"):
        return "Effetto bloccato dal Labirinto."


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_labirinto_di_cnosso_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_labirinto_di_cnosso_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Minotauro del Labirinto", "hg") and c.pool("s"))


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:activation_block": when_activation_block}
