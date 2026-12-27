from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tiro della corda"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    c.add(c.pick("r"), "Nettare", 2 * c.count("s", ["Deva", "Asura"]))
    if c.has("Deva") and c.has("Asura"):
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tiro_della_corda_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_tiro_della_corda_play": on_play}
