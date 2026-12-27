from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Adapa, saggio di Eridu"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = c.transfer("Acqua")
    c.heal(2 * n)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_adapa_saggio_di_eridu_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_adapa_saggio_di_eridu_activate": on_activate}
