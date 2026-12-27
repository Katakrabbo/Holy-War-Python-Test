from __future__ import annotations

from holywar.effects.card_scripts.operations import dispatch

CARD_NAME = """Fiamma Primordiale"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}


def burn_attacker(c, value):
    attacker = c.x
    if c.mine or attacker not in c.q.attack + c.q.defense:
        return
    damage = dispatch(c.e, "retaliation_damage", c.i, 2, card=c.u)
    damage = c.e._apply_damage_mitigation(c.j, damage, target_uid=attacker)
    if damage <= 0 or c.faith(attacker) <= 0:
        return
    with c.e.credit_effect(c.i, c.u):
        before = c.faith(attacker)
        if c.e.blocks_faith_loss(attacker, damage, c.u):
            return
        c.e.take_damage(attacker, damage)
        after = c.faith(attacker)
        c.e.state.log(
            f"{CARD_NAME} infligge {damage} danni a {c.name(attacker)} (Fede {before} → {after})."
        )
        if after == 0:
            c.e.destroy_saint_by_uid(c.j, attacker, cause="effect", by_whom=c.u)
            if attacker not in c.q.attack + c.q.defense:
                c.heal(2)


RULE_HOOKS = {"listen:on_attack_committed": burn_attacker}
