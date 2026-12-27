"""Timing of optional reactions. Permanent and mandatory effects keep their own rules."""

SPELL_TYPES = {"benedizione", "maledizione"}
CHAIN_EVENTS = {"attack", "spell", "curse", "target", "destroy", "summon", "saint",
                "sin", "before_destroy", "discard", "field"}


def response_event(script):
    if script and script.chain_mode in ("reaction", "both") and script.chain_event != "field":
        return script.chain_event
    return None


def manual_spell(inst, script):
    return (inst.definition.card_type.casefold() in SPELL_TYPES
            and (not script or script.chain_mode in ("manual", "both")))


def responses_enabled(engine, side, uid=None):
    if uid:
        from holywar.effects.runtime import runtime_cards
        script = runtime_cards.get_script(engine.state.instances[uid].effect_name)
        if script and script.chain_mode == "manual":
            return False
    return engine.state.phase != "preparation" and getattr(engine, "responses_enabled", lambda _: True)(side)
