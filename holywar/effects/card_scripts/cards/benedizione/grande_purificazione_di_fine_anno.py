from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Grande purificazione di fine anno"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.p.building and c.ask():
        c.call("Santuario sul torrente", "lg")
    c.heal(4 * len(c.move_many(c.many("g", 4, "M", upto=True), "x")))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_grande_purificazione_di_fine_anno_play"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_grande_purificazione_di_fine_anno_play": on_play}
