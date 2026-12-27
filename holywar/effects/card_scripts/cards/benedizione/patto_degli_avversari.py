from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Patto degli avversari"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.search(["Deva", "Asura"])
    if a and c.has("Asura" if c.iscard(a, "Deva") else "Deva") and c.ask():
        c.summon(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_patto_degli_avversari_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_patto_degli_avversari_play": on_play}
