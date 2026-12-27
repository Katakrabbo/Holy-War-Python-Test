from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ixquic, madre dei gemelli"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("*Chicco")
    if c.has(["Hunahpu", "Ixbalanque"]):
        c.summon(c.pick("g", "*Chicco", True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ixquic_madre_dei_gemelli_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ixquic_madre_dei_gemelli_enter": on_enter}
