from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Taglio del riflesso"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.ban_top()
    c.heal(len(c.p.excommunicated))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_taglio_del_riflesso_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_taglio_del_riflesso_play": on_play}
