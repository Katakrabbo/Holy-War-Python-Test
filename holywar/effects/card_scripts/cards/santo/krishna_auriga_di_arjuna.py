from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Krishna, auriga di Arjuna"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.call("Arjuna, fratello Pandava", "hg", "attack")


def when_activation_block(c, value):
    u = c.u
    x = c.x
    if (
        not c.mine
        and c.name(c.front(u)) == "Arjuna, fratello Pandava"
        and (c.e.state.active_player == c.i)
        and (x in c.pool("S"))
    ):
        return "Effetto annullato."


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_krishna_auriga_di_arjuna_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_krishna_auriga_di_arjuna_enter": on_enter}
RULE_HOOKS = {"listen:activation_block": when_activation_block}
