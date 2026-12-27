from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Terza Porta del Kur"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.discard()
    if a:
        c.draw(3)
    if c.iscard(a, "A") and c.ask():
        c.call("Palazzo di Ganzer", "l")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_terza_porta_del_kur_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_terza_porta_del_kur_play": on_play}
