from __future__ import annotations

CARD_NAME = "Cao Guojiu"

BAXIAN_NAMES = [
    "Lu Dongbin",
    "He Xian'gu",
    "Li Tieguai",
    "Han Xiangzi",
    "Lan Caihe",
    "Zhang Guolao",
    "Cao Guojiu",
    "Zhongli Quan",
]

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "auto",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "protection_rules": [
        {
            "event": "target_by_effect",
            "source_owner": "enemy",
            "target_owner": "friendly",
            "target_names": BAXIAN_NAMES,
        }
    ],
}


def block_activation(runtime, engine, reason, *, player_idx, uid, **_):
    if reason:
        return reason
    enemy = engine.state.players[1-player_idx]
    names = {engine.state.instances[key].effect_name for key in enemy.attack + enemy.defense if key}
    if CARD_NAME not in names:
        return None
    count = len(names.intersection(BAXIAN_NAMES))
    card_type = engine.state.instances[uid].definition.card_type.lower()
    if count >= 6 or (count >= 4 and card_type in {"benedizione", "maledizione"}):
        return f"{CARD_NAME} impedisce questa attivazione ({count} Ba Xian diversi)."
    return None


RULE_HOOKS = {"activation_block": block_activation}
