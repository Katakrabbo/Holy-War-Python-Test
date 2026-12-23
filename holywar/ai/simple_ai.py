from __future__ import annotations

import copy
import random
import unicodedata
from dataclasses import dataclass, replace
from itertools import combinations, islice, product

from holywar.core.card_play import artifact_play_slots, hand_play_cost
from holywar.data.models import CardDefinition
from holywar.effects.card_scripts.operations import active, dispatch

from holywar.core.engine import ActionResult, GameEngine
from holywar.effects.runtime import runtime_cards

SAINT_TYPES = {"santo", "token"}
QUICK_TYPES = {"benedizione", "maledizione"}


@dataclass(frozen=True)
class Move:
    kind: str
    hand_index: int | None = None
    target: str | None = None
    from_slot: int | None = None
    target_slot: int | None = None
    score: int = 0
    source: str | None = None
    choice_source: str | None = None
    choice: str | None = None
    decline: str | None = None


def _norm(text: object) -> str:
    value = unicodedata.normalize("NFKD", str(text or ""))
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return value.strip().lower()


def _safe_int(value: object, default: int = 0) -> int:
    if value is None:
        return default
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str):
        try:
            return int(float(value))
        except ValueError:
            return default
    return default


def _card_type(engine: GameEngine, uid: str) -> str:
    return _norm(engine.state.instances[uid].definition.card_type)


def _faith(engine: GameEngine, uid: str) -> int:
    inst = engine.state.instances[uid]
    return max(0, _safe_int(inst.current_faith, _safe_int(inst.definition.faith)))


def _strength(engine: GameEngine, uid: str) -> int:
    try:
        return max(0, engine.get_effective_strength(uid))
    except Exception:
        return max(0, _safe_int(engine.state.instances[uid].definition.strength))


def _permanent_value(engine: GameEngine, uid: str) -> int:
    inst = engine.state.instances[uid]
    ctype = _norm(inst.definition.card_type)
    text = _norm(inst.definition.effect_text)

    value = 0

    if ctype in SAINT_TYPES:
        value += _faith(engine, uid) * 5
        value += _strength(engine, uid) * 7

        if "non puo attaccare" in text:
            value -= 8
        if "pesca" in text:
            value += 10
        if "evoca" in text or "token" in text:
            value += 12
        if "distrugg" in text or "scomunic" in text:
            value += 12
        if "ogni fine turno" in text or "fine turno" in text:
            value += 10

    elif ctype == "artefatto":
        value += 28 + _safe_int(inst.definition.faith) * 3
        if "forza" in text or "+" in text:
            value += 14
        if "pesca" in text:
            value += 12
        if "annulla" in text or "barriera" in text:
            value += 12

    elif ctype == "edificio":
        value += 38 + _safe_int(inst.definition.faith) * 3
        if "ogni" in text or "fine turno" in text or "inizio turno" in text:
            value += 16
        if "evoca" in text or "token" in text:
            value += 16

    elif ctype == "innata":
        value += 45

    value = runtime_cards.apply_rule(engine, "ai_score", value, uid=uid, stage="permanent")

    return value


def _board_value(engine: GameEngine, player_idx: int) -> int:
    player = engine.state.players[player_idx]
    opponent = engine.state.players[1 - player_idx]

    score = 0

    score += (opponent.sin - player.sin) * 4
    score += player.inspiration
    score += player.temporary_inspiration
    score += len(player.hand) * 14
    score -= len(opponent.hand) * 5

    for uid in player.attack:
        if uid is not None:
            score += _permanent_value(engine, uid)
            score += _strength(engine, uid) * 3

    for uid in player.defense:
        if uid is not None:
            score += int(_permanent_value(engine, uid) * 0.85)
            score += _faith(engine, uid) * 2

    for uid in player.artifacts:
        if uid is not None:
            score += _permanent_value(engine, uid)

    if player.building is not None:
        score += _permanent_value(engine, player.building)

    for uid in opponent.attack:
        if uid is not None:
            score -= int(_permanent_value(engine, uid) * 1.15)
            score -= _strength(engine, uid) * 4

    for uid in opponent.defense:
        if uid is not None:
            score -= int(_permanent_value(engine, uid) * 0.85)

    for uid in opponent.artifacts:
        if uid is not None:
            score -= int(_permanent_value(engine, uid) * 0.9)

    if opponent.building is not None:
        score -= int(_permanent_value(engine, opponent.building) * 1.1)

    if opponent.sin >= 100:
        score += 100000

    if player.sin >= 100:
        score -= 100000

    if engine.state.winner == player_idx:
        score += 1000000
    elif engine.state.winner == 1 - player_idx:
        score -= 1000000

    return score


def _slots(engine, side):
    player = engine.state.players[side]
    for prefix, row in (("a", player.attack), ("d", player.defense), ("r", player.artifacts)):
        for n, uid in enumerate(row, 1):
            if uid:
                yield prefix + str(n), uid
    if player.building:
        yield "b", player.building


def _targets(engine, side, uid, actions):
    """Use the same candidate pools and multi-step format as the human picker."""
    steps = []
    for index, action in enumerate(actions):
        spec = action.target
        if not runtime_cards._target_requires_manual_selection(spec):
            continue
        pool = runtime_cards._collect_selectable_targets_for_manual_target(
            engine, side, spec, source_uid=uid
        )
        minimum = runtime_cards._required_min_targets_for_manual_target(spec)
        maximum = min(len(pool), spec.max_targets if spec.max_targets is not None else 1)
        if maximum < minimum:
            continue
        variants = [
            ",".join(group) for n in {minimum, maximum} for group in islice(combinations(pool, n), 10)
        ]
        if variants:
            steps.append((index, variants))
    if not steps:
        return [None]
    if len(steps) == 1:
        return steps[0][1]
    return [
        "seq:" + ";;".join(f"{step[0]}={choice}" for step, choice in zip(steps, choices))
        for choices in islice(product(*(v for _, v in steps)), 12)
    ]


def _plays(engine, side, quick=None):
    player = engine.state.players[side]
    seen = set()
    budget = dispatch(engine, "budget", side, player.inspiration + player.temporary_inspiration)
    for index in (range(len(player.hand)) if quick is None else quick):
        uid = player.hand[index]
        inst = engine.state.instances[uid]
        kind = _card_type(engine, uid)
        cost = hand_play_cost(engine, side, index, inst)
        key = (inst.effect_name, cost, inst.current_faith, tuple(inst.blessed), tuple(inst.cursed))
        if key in seen or (quick is None and cost > budget):
            continue
        seen.add(key)
        script = runtime_cards.get_script(inst.effect_name)
        targets = _targets(engine, side, uid, script.on_play_actions if script else [])
        if quick is not None or kind in QUICK_TYPES:
            if targets == [None] and script and script.play_targeting not in ("auto", "none"):
                owner = runtime_cards.quick_target_owner(inst.effect_name, kind)
                targets += [slot for slot, _ in _slots(engine, side if owner == "me" else 1 - side)]
            for target in targets:
                yield Move("quick" if quick is not None else "play", hand_index=index, target=target)
        elif kind == "artefatto":
            for slot in artifact_play_slots(engine, side):
                for target in targets:
                    placement = f"r{slot + 1}"
                    yield Move("play", hand_index=index, target=placement + ("|effect:" + target if target else ""))
        elif kind in SAINT_TYPES:
            field = (
                engine.state.players[1 - side]
                if runtime_cards.get_play_owner(inst.effect_name) == "opponent"
                else player
            )
            for prefix, row in (("a", field.attack), ("d", field.defense)):
                for n, unit in enumerate(row):
                    if unit or (prefix == "d" and not field.attack[n]):
                        continue
                    for target in targets:
                        placement = prefix + str(n + 1)
                        yield Move(
                            "play",
                            hand_index=index,
                            target=placement + ("|effect:" + target if target else ""),
                        )
        else:
            for target in targets:
                yield Move("play", hand_index=index, target=target)


def _moves(engine, side):
    p, q = engine.state.players[side], engine.state.players[1 - side]
    if engine.state.phase != "preparation":
        targets = [i for i, uid in enumerate(q.attack) if uid]
        if not targets and not any(q.defense):
            targets = [None]
        for i, uid in enumerate(p.attack + p.defense):
            if not uid:
                continue
            inst = engine.state.instances[uid]
            if i >= len(p.attack) and not runtime_cards.get_can_attack_from_defense(inst.effect_name):
                continue
            slot = i if i < len(p.attack) else len(p.attack) - 1 - i
            for target in targets:
                if engine._validate_attack_preconditions(side, 1 - side, uid, inst, target) is None:
                    yield Move("attack", from_slot=slot, target_slot=target)
    sources = dict(_slots(engine, side))
    for uid in active(engine, side):
        if uid not in sources.values():
            prefix = "innate" if _card_type(engine, uid) == "innata" else "equipment"
            sources[prefix + uid] = uid
    for slot, uid in sources.items():
        script = runtime_cards.get_script(engine.state.instances[uid].effect_name)
        if not script or not script.on_activate_actions:
            continue
        if script.activate_once_per_turn and not engine.can_activate_once_per_turn(uid):
            continue
        for target in _targets(engine, side, uid, script.on_activate_actions):
            if runtime_cards.can_activate(engine, side, uid, target)[0]:
                yield Move("activate", source=slot, target=target)
    yield from _plays(engine, side)


def _position(engine, side):
    score = _board_value(engine, side)
    for idx, sign in ((side, 1), (1 - side, -1)):
        player = engine.state.players[idx]
        score -= sign * max(0, player.sin - 70) * 5
        if engine.state.flags.get("attack_shield_turn", {}).get(str(idx)) == engine.state.turn_number:
            score += sign * 15
        for uid in active(engine, idx):
            if _card_type(engine, uid) == "innata":
                score += sign * 65
            inst = engine.state.instances[uid]
            if any(tag.startswith("barrier_once:") for tag in inst.blessed):
                score += sign * 22
            counters = engine.state.flags.get("card_counters", {}).get(uid, {})
            score += sign * sum(min(6, n) * 4 for n in counters.values())
        if not any(player.attack + player.defense):
            threats = engine.state.players[1 - idx].attack
            damage = sum(_strength(engine, u) for u in threats if u)
            if damage and player.sin + damage >= 100:
                score -= sign * 300
    return score


def _sandbox(engine, side, *, mask=False):
    # Rebuild the event bus from the copied board. Never copy callbacks bound
    # to the live UI or use the match RNG to evaluate alternative moves.
    state = replace(
        engine.state,
        players=copy.deepcopy(engine.state.players),
        flags=copy.deepcopy(engine.state.flags),
        logs=[],
        instances={
            uid: replace(
                inst,
                definition=replace(inst.definition, aliases=list(inst.definition.aliases)),
                blessed=list(inst.blessed),
                cursed=list(inst.cursed),
            )
            for uid, inst in engine.state.instances.items()
        },
    )
    if mask:
        enemy = state.players[1 - side]
        hidden = enemy.hand + enemy.deck
        if state.phase == "preparation":
            hidden += [u for _, u in _slots(engine, 1 - side)]
            enemy.attack = [None] * len(enemy.attack)
            enemy.defense = [None] * len(enemy.defense)
            enemy.artifacts = [None] * len(enemy.artifacts)
            enemy.building = None
            state.flags.get("innate_active_uids", {}).pop(str(1 - side), None)
        for uid in hidden:
            inst = state.instances[uid]
            inst.definition = CardDefinition("Carta coperta", "Carta", "", None, None, "", "")
            inst.current_faith = None
            inst.blessed.clear()
            inst.cursed.clear()
        # A player knows the contents of their deck, not the next draw.
        deck = state.players[side].deck
        deck.sort()
        random.Random(state.turn_number).shuffle(deck)
    return GameEngine(state, seed=state.turn_number)


def _execute(engine, side, move):
    if move.kind == "activate":
        return engine.activate_ability(side, move.source, move.target)
    if move.kind == "attack":
        return engine.attack(side, move.from_slot, move.target_slot)
    if move.kind == "quick":
        return engine.quick_play(side, move.hand_index, move.target)
    return engine.play_card(side, move.hand_index, move.target)


def _try_move(parent, side, move, alternatives=None):
    trial = _sandbox(parent, side)

    def choose(owner, source, prompt, options):
        if not options:
            if owner == side and alternatives is not None and not alternatives:
                alternatives.append(replace(move, choice_source=source, decline=prompt))
            return not (owner == side and move.choice_source == source and move.decline == prompt)
        if owner == side and source == move.choice_source and move.choice in options:
            return move.choice
        if owner == side and alternatives is not None and not alternatives:
            alternatives.extend(replace(move, choice_source=source, choice=u) for u in options[1:5])
        return options[0]

    trial.choose_effect = choose
    result = _execute(trial, side, move)
    if not result.ok:
        return None
    return trial


def _evaluate(parent, side, moves, *, explore=False):
    base = _position(parent, side)
    for move in moves:
        alternatives = [] if explore else None
        first = _try_move(parent, side, move, alternatives)
        if first is None:
            continue
        for option in [move] + (alternatives or []):
            trial = first if option == move else _try_move(parent, side, option)
            if trial is None:
                continue
            delta = _position(trial, side) - base
            if trial.state.flags.get("_runtime_waiting_for_reveal"):
                delta += 12
            if (
                option.kind == "play"
                and _card_type(parent, parent.state.players[side].hand[option.hand_index]) == "innata"
            ):
                delta += 80
            yield replace(option, score=delta), trial


def _ranked_moves(engine, side, rng, quick=None):
    root = _sandbox(engine, side, mask=True)
    candidates = _moves(root, side) if quick is None else _plays(root, side, quick)
    scored = []
    for move, child in _evaluate(root, side, candidates, explore=True):
        if child.state.winner == side:
            return [move]
        scored.append((move, child))
    scored.sort(key=lambda pair: pair[0].score, reverse=True)
    # Explore different first actions before spending the last Inspiration.
    # Replan after the actual action, including any responses by the opponent.
    ranked = []
    explored = set()
    remaining = 32 if quick is None else 0
    for move, child in scored:
        key = (move.kind, move.hand_index, move.source, move.from_slot)
        if (
            remaining
            and len(explored) < 5
            and key not in explored
            and child.state.active_player == side
            and child.state.winner is None
            and not child.state.flags.get("_runtime_waiting_for_reveal")
        ):
            explored.add(key)
            best = 0
            limit = min(remaining, 8)
            for follow, final in _evaluate(child, side, islice(_moves(child, side), limit)):
                if final.state.winner == side:
                    return [replace(move, score=1000000)]
                best = max(best, follow.score)
            remaining -= limit
            if move.score > 0 or best + move.score > scored[0][0].score:
                move = replace(move, score=move.score + int(best * 0.8))
        if move.score > 0:
            ranked.append(move)
    return sorted(ranked, key=lambda move: move.score, reverse=True)


def choose_action(engine: GameEngine, player_idx: int, rng: random.Random, *, quick=None) -> ActionResult:
    if engine.state.winner is not None or (quick is None and player_idx != engine.state.active_player):
        return ActionResult(True, "AI passa.")
    ranked = _ranked_moves(engine, player_idx, rng, quick)
    if not ranked:
        return ActionResult(True, "AI passa.")
    move = ranked[0]
    if not move.choice and not move.decline:
        return _execute(engine, player_idx, move)
    original = getattr(engine, "choose_effect", None)

    def choose(owner, source, prompt, options):
        if owner == player_idx and source == move.choice_source and not options and move.decline == prompt:
            return False
        if owner == player_idx and source == move.choice_source and options and move.choice in options:
            return move.choice
        if original:
            return original(owner, source, prompt, options)
        return options[0] if options else True

    engine.choose_effect = choose
    try:
        return _execute(engine, player_idx, move)
    finally:
        engine.choose_effect = original
