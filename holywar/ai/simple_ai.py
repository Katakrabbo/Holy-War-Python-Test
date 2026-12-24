from __future__ import annotations

import copy
import os
import random
import unicodedata
from functools import lru_cache
from dataclasses import dataclass, replace
from itertools import combinations, islice, product

from holywar.core.card_play import artifact_play_slots, hand_play_cost
from holywar.data.models import CardDefinition
from holywar.effects.card_scripts.deck_plans import plan_for
from holywar.effects.card_scripts.operations import active, dispatch

from holywar.core.engine import ActionResult, GameEngine
from holywar.core.state import CardInstance
from holywar.effects.runtime import runtime_cards

USE_DECK_PLANS = os.getenv("HOLYWAR_AI", "hybrid").lower() == "hybrid"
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
    decisions: tuple[tuple[str, str, object], ...] = ()


@lru_cache(maxsize=4096)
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


def _permanent_value(engine: GameEngine, uid: str, strength: int | None = None) -> int:
    inst = engine.state.instances[uid]
    ctype = _norm(inst.definition.card_type)
    text = _norm(inst.definition.effect_text)

    value = 0

    if ctype in SAINT_TYPES:
        # Extra durability has diminishing returns. A hit on an effectively
        # unkillable wall should not outrank a hit that sets up a real kill.
        faith = _faith(engine, uid)
        value += min(faith, 18) * 5 + min(30, max(0, faith - 18))
        value += min(25, _strength(engine, uid) if strength is None else strength) * 7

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
    # Three cards are normally drawn per turn. Keeping all eight slots full
    # makes the next draw phase worth much less.
    score += min(5, len(player.hand)) * 14 + max(0, len(player.hand) - 5) * 5
    score -= min(5, len(opponent.hand)) * 10 + max(0, len(opponent.hand) - 5) * 4

    for uid in player.attack:
        if uid is not None:
            strength = _strength(engine, uid)
            score += _permanent_value(engine, uid, strength) + strength * 3

    for uid in player.defense:
        if uid is not None:
            score += int(_permanent_value(engine, uid) * 0.85)
            score += min(18, _faith(engine, uid)) * 2

    for uid in player.artifacts:
        if uid is not None:
            score += _permanent_value(engine, uid)

    if player.building is not None:
        score += _permanent_value(engine, player.building)

    for uid in opponent.attack:
        if uid is not None:
            strength = _strength(engine, uid)
            score -= int(_permanent_value(engine, uid, strength) * 1.15) + strength * 4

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
        key = (inst.effect_name, cost, inst.current_faith, inst.definition.strength,
               tuple(inst.blessed), tuple(inst.cursed))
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


def _board_moves(engine, side):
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


def _moves(engine, side):
    yield from _board_moves(engine, side)
    yield from _plays(engine, side)


def _reserve_value(engine, side):
    """Estimate the value of keeping a second wave against visible removal."""
    player, enemy = engine.state.players[side], engine.state.players[1 - side]
    if not enemy.hand and not enemy.deck:
        return 0
    units = [u for u in player.attack + player.defense if u]
    if len(units) < 3 or sum(bool(u) for u in enemy.attack) >= sum(bool(u) for u in player.attack):
        return 0
    # Public discard history is evidence, not knowledge of the opponent's hand.
    wipes = 0
    for uid in enemy.graveyard + enemy.excommunicated:
        text = _norm(engine.state.instances[uid].definition.effect_text)
        if "distruggi tutti i santi" in text or "distruggi tutti gli altri santi" in text:
            wipes += 1
    if not wipes:
        return 0
    reserve = any(_card_type(engine, uid) in SAINT_TYPES for uid in player.hand)
    exposure = min(45, 15 + wipes * 10)
    return -exposure * (len(units) - 2) - (0 if reserve else exposure)


def _position(engine, side):
    score = _board_value(engine, side) + _reserve_value(engine, side)
    if USE_DECK_PLANS:
        score += plan_for(engine, side).value
    for idx, sign in ((side, 1), (1 - side, -1)):
        player = engine.state.players[idx]
        score -= sign * max(0, player.sin - 70) * 5
        # Exhausting the last playable card is a second loss condition.
        if not player.deck:
            remaining = len(player.hand) + sum(bool(u) for u in player.attack + player.defense)
            score -= sign * max(0, 3 - remaining) * 42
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
        # Pressure depends on who can still attack. Exhausted attackers cannot
        # threaten another direct hit until their next refresh.
        if not any(player.attack + player.defense) and engine.state.active_player != idx:
            threats = engine.state.players[1 - idx].attack
            damage = sum(_strength(engine, u) for u in threats if u
                         and not engine.state.instances[u].exhausted
                         and runtime_cards.get_can_attack(engine.state.instances[u].effect_name))
            if damage and player.sin + damage >= 100:
                score -= sign * 300
    return score


def hidden_opponent_cards(engine, side):
    state = engine.state
    other = str(1 - side)
    enemy = state.players[1 - side]
    hidden = set(enemy.hand + enemy.deck + enemy.white_deck)
    if state.flags.get("deck_graveyard_merge_active", {}).get(other):
        hidden.update(enemy.graveyard)
    if state.phase == "preparation":
        hidden.update(enemy.graveyard + enemy.excommunicated)
        hidden.update(u for _, u in _slots(engine, 1 - side))
        hidden.update(state.flags.get("innate_active_uids", {}).get(other, []))
    return hidden


def _sandbox(engine, side, *, mask=False):
    # Rebuild the event bus from the copied board. Never copy callbacks bound
    # to the live UI or use the match RNG to evaluate alternative moves.
    state = replace(
        engine.state,
        players=copy.deepcopy(engine.state.players),
        flags=copy.deepcopy(engine.state.flags),
        logs=[],
        instances={
            uid: CardInstance(
                uid, CardDefinition(d.name, d.card_type, d.crosses, d.faith, d.strength,
                                    d.effect_text, d.expansion, d.is_token, d.aliases.copy()),
                inst.owner, inst.current_faith, inst.exhausted, inst.blessed.copy(), inst.cursed.copy(),
            )
            for uid, inst in engine.state.instances.items()
            for d in (inst.definition,)
        },
    )
    if mask:
        enemy = state.players[1 - side]
        hidden = hidden_opponent_cards(engine, side)
        if state.phase == "preparation":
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
        shuffle = random.Random(state.turn_number)
        own = state.players[side]
        decks = [own.deck, own.white_deck]
        merged = state.flags.get("deck_graveyard_merge_active", {})
        for idx, player in enumerate(state.players):
            if merged.get(str(idx)):
                decks.append(player.graveyard)
        for deck in decks:
            deck.sort()
            shuffle.shuffle(deck)
    return GameEngine(state, seed=state.turn_number)


def _pending_result(root, side, options, minimum, maximum, fallback, limit):
    answers = (",".join(group) for n in range(minimum, min(maximum, len(options)) + 1)
               for group in combinations(options, n))
    best = None
    for answer in dict.fromkeys([fallback, *islice(answers, limit)]):
        trial = _sandbox(root, side)
        flags = trial.state.flags
        flags["_runtime_choice_selected"] = answer
        flags["_runtime_choice_ready"] = True
        flags["_runtime_waiting_for_reveal"] = False
        flags.pop("_runtime_reveal_card", None)
        runtime_cards.resume_pending_effect(trial)
        trial.resume_pending_draws()
        score = _position(trial, side)
        if best is None or score > best[0]:
            best = score, answer, trial
    return best


def choose_pending_effect(engine, side, options, minimum, maximum, fallback):
    """Compare legal answers to a pending web decision on private copies."""
    root = _sandbox(engine, side, mask=True)
    return _pending_result(root, side, options, minimum, maximum, fallback, 24)[1]


def _resolve_pending(trial):
    """Continue simulated reveals instead of awarding points for opening a dialog."""
    for _ in range(6):
        flags = trial.state.flags
        if not flags.get("_runtime_waiting_for_reveal") or trial.state.winner is not None:
            break
        owner = int(flags.get("_runtime_choice_owner", trial.state.active_player))
        raw = flags.get("_runtime_choice_candidates") or flags.get("_runtime_choice_values") or ""
        options = [v for v in raw.split(";;") if v]
        minimum = int(flags.get("_runtime_choice_min_targets") or 0) if options else 0
        maximum = int(flags.get("_runtime_choice_max_targets", 1))
        fallback = ",".join(options[:minimum])
        trial = _pending_result(trial, owner, options, minimum, maximum, fallback, 6)[2]
    return trial


def _execute(engine, side, move):
    if move.kind == "activate":
        return engine.activate_ability(side, move.source, move.target)
    if move.kind == "attack":
        return engine.attack(side, move.from_slot, move.target_slot)
    if move.kind == "quick":
        return engine.quick_play(side, move.hand_index, move.target)
    return engine.play_card(side, move.hand_index, move.target)


def _execute_choices(engine, side, move, alternatives=None):
    """Record each decision by occurrence. The same card can ask twice."""
    path = []
    original = getattr(engine, "choose_effect", None)
    original_many = getattr(engine, "choose_cards", None)
    original_slot = engine.choose_summon_slot

    def decide(source, prompt, answers):
        index = len(path)
        if index < len(move.decisions):
            src, question, answer = move.decisions[index]
            if (src, question) == (source, prompt) and answer in answers:
                path.append(move.decisions[index])
                return answer
        if alternatives is not None:
            for answer in answers[1:]:
                branch = (*path, (source, prompt, answer))
                alternatives.append(replace(move, decisions=branch))
        path.append((source, prompt, answers[0]))
        return answers[0]

    def choose(owner, source, prompt, options):
        if owner != side and original:
            return original(owner, source, prompt, options)
        if owner != side:
            return options[0] if options else True
        return decide(source, prompt, options or [True, False])

    def many(owner, source, prompt, options, count):
        if owner != side and original_many:
            return original_many(owner, source, prompt, options, count)
        if owner != side or len(options) <= count:
            return options[:count]
        return list(decide(source, prompt, list(islice(combinations(options, count), 16))))

    def summon(owner, uid, slots):
        if owner != side or not USE_DECK_PLANS:
            return original_slot(owner, uid, slots) if original_slot else slots[0]
        # Keep distinct front/back pairings without spending the choice budget
        # on interchangeable empty columns or artifact slots.
        player = engine.state.players[owner]
        choices = [slots[0]]
        for slot in slots[1:]:
            if slot.startswith("d") and player.attack[int(slot[1:]) - 1]:
                choices.append(slot)
            elif slot.startswith("a") and player.defense[int(slot[1:]) - 1]:
                choices.append(slot)
        return decide(uid, "summon_slot", choices) if len(choices) > 1 else choices[0]

    engine.choose_summon_slot = summon
    engine.choose_effect = choose
    engine.choose_cards = many
    try:
        return _execute(engine, side, move)
    finally:
        engine.choose_effect = original
        engine.choose_cards = original_many
        engine.choose_summon_slot = original_slot


def _evaluate(parent, side, moves, *, explore=0, perspective=None):
    observer = side if perspective is None else perspective
    base = _position(parent, observer) if perspective is None else 0
    for move in moves:
        # Iterate a growing queue: declining an effect can itself open new choices.
        queue = [move]
        for option in islice(queue, 1 + explore):
            trial = _sandbox(parent, side)
            result = _execute_choices(trial, side, option, queue if len(queue) <= explore else None)
            if not result.ok:
                continue
            trial = _resolve_pending(trial)
            delta = _position(trial, observer) - base
            if (option.kind == "play"
                    and _card_type(parent, parent.state.players[side].hand[option.hand_index]) == "innata"):
                delta += 80
            yield replace(option, score=delta), trial


def _source(move):
    return move.kind, move.hand_index, move.source, move.from_slot


def _diverse(items, key):
    """Round robin across sources before trying more targets for one card."""
    groups = {}
    for item in items:
        groups.setdefault(key(item), []).append(item)
    rows = list(groups.values())
    while rows:
        for row in rows:
            yield row.pop(0)
        rows = [row for row in rows if row]


def _can_continue(engine, side):
    state = engine.state
    return (state.winner is None and state.active_player == side
            and not state.flags.get("_runtime_waiting_for_reveal"))


def _tactical_key(engine):
    """Group similar outcomes for beam diversity, never for rule validation."""
    state = engine.state
    def unit(uid):
        if not uid:
            return None
        card = state.instances[uid]
        return (uid, card.current_faith, card.definition.strength, card.exhausted,
                tuple(card.blessed), tuple(card.cursed))

    players = tuple((p.sin, p.inspiration, p.temporary_inspiration, tuple(p.hand),
                  tuple(unit(u) for u in p.attack + p.defense + p.artifacts + [p.building]),
                  len(p.deck), tuple(p.graveyard)) for p in state.players)
    return players, tuple(repr(state.flags.get(key)) for key in
                          ("card_counters", "attack_shield_turn", "activated_turn", "rule_turn"))


def _distinct(lines):
    seen = set()
    for line in lines:
        key = _tactical_key(line.board)
        if key not in seen:
            seen.add(key)
            yield line


def _reply_cost(engine, side):
    """Search public counterplay, including the rest of an ongoing enemy turn."""
    enemy = 1 - side
    before = _position(engine, side)
    trial = _sandbox(engine, side)
    if _can_continue(trial, side):
        trial.end_turn()
        trial = _resolve_pending(trial)
        if _can_continue(trial, enemy):
            trial.start_turn()
            trial = _resolve_pending(trial)
    if trial.state.winner == enemy:
        return 500000
    if trial.state.winner == side:
        return -500000

    # The opponent may pass or combine attacks, activations and shield breaks.
    worst = _position(trial, side)
    frontier = [trial]
    for depth in range(5):
        replies = []
        for parent in frontier:
            if not _can_continue(parent, enemy):
                continue
            moves = _diverse(_board_moves(parent, enemy), _source)
            for move, child in _evaluate(parent, enemy, islice(moves, 12 if not depth else 7),
                                         explore=2 if not depth else 0, perspective=side):
                if child.state.winner == enemy:
                    return 500000
                value = move.score
                worst = min(worst, value)
                if child.state.winner is None:
                    replies.append(_Line(move, child, value))
        if not replies:
            break
        replies.sort(key=lambda line: line.value)
        frontier = [line.board for line in islice(_distinct(replies), 2)]
    return int((before - worst) * 0.85)


@dataclass
class _Line:
    first: Move
    board: GameEngine
    value: int


def _script_priority(engine, side):
    plan = plan_for(engine, side)
    p = engine.state.players[side]
    slots = dict(_slots(engine, side))
    actions = [("activate", name) for name in plan.activations]
    actions.extend(("play", name) for name in plan.plays)

    def priority(move):
        uid = p.hand[move.hand_index] if move.kind == "play" else slots.get(move.source)
        if uid:
            action = move.kind, engine.state.instances[uid].effect_name
            if action in actions:
                return actions.index(action)
        return len(actions)

    return priority


def _continuations(board, side):
    moves = _moves(board, side)
    if USE_DECK_PLANS:
        moves = sorted(moves, key=_script_priority(board, side))
    # One placement per source first, including unplanned tactical moves.
    return _diverse(moves, _source)


def _ranked_moves(engine, side, rng, quick=None):
    root = _sandbox(engine, side, mask=True)
    candidates = _moves(root, side) if quick is None else _plays(root, side, quick)
    frontier = []
    for move, child in _evaluate(root, side, candidates, explore=12):
        if child.state.winner == side:
            return [move]
        frontier.append(_Line(move, child, move.score))
    if not frontier:
        return []
    if quick is not None:
        # Healing just above a damage threshold can save a key unit. Preserve
        # the card if responding now does not improve the predicted outcome.
        passing = _reply_cost(root, side)
        answers = []
        for line in _distinct(sorted(frontier, key=lambda line: -line.value)):
            score = line.value + passing - _reply_cost(line.board, side)
            if score > 0:
                answers.append(replace(line.first, score=score))
        return sorted(answers, key=lambda m: m.score, reverse=True)

    # Keep several independent plans alive, including costly setup moves.
    # A small depth penalty breaks ties in favour of shorter combinations.
    setup = root.state.phase == "preparation"
    plans = list(frontier)
    finishing = root.state.players[1 - side].sin >= 70
    priority = _script_priority(root, side) if USE_DECK_PLANS else None
    for depth in range(1, 4 if setup else (9 if finishing else 7)):
        frontier.sort(key=lambda line: line.value, reverse=True)
        branches = _diverse(_distinct(line for line in frontier if _can_continue(line.board, side)),
                            lambda line: _source(line.first))
        following = []
        selected = list(islice(branches, 6 if depth == 1 else (4 if finishing else 3)))
        if priority and selected:
            # Reserve one extra branch for a setup play that scores poorly
            # until its payoff. Never evict an existing tactical candidate.
            candidate = min((line for line in frontier if _can_continue(line.board, side)),
                            key=lambda line: priority(line.first))
            if priority(candidate.first) < min(priority(line.first) for line in selected):
                selected.append(candidate)
        for line in selected:
            moves = _continuations(line.board, side)
            for follow, final in _evaluate(line.board, side, islice(moves, 12 if depth < 3 else 8),
                                           explore=2 if depth < 3 else 0):
                if final.state.winner == side:
                    return [replace(line.first, score=1000000)]
                following.append(_Line(line.first, final, line.value + follow.score - 2))
        if not following:
            break
        plans.extend(following)
        frontier = following

    plans.sort(key=lambda line: line.value, reverse=True)
    if setup:
        return [replace(line.first, score=line.value) for line in plans if line.value > 0][:1]

    # Compare against passing, so even a material sacrifice can be correct
    # when the opponent would otherwise win on their next turn.
    passing = _reply_cost(root, side)
    ranked = {}
    for line in islice(_diverse(_distinct(plans), lambda item: _source(item.first)), 7):
        score = line.value + passing - _reply_cost(line.board, side)
        if score > ranked.get(line.first, 0):
            ranked[line.first] = score
    return sorted((replace(move, score=value) for move, value in ranked.items()),
                  key=lambda move: move.score, reverse=True)


def choose_action(engine: GameEngine, player_idx: int, rng: random.Random, *, quick=None) -> ActionResult:
    if engine.state.winner is not None or (quick is None and player_idx != engine.state.active_player):
        return ActionResult(True, "AI passa.")
    ranked = _ranked_moves(engine, player_idx, rng, quick)
    if not ranked:
        return ActionResult(True, "AI passa.")
    move = ranked[0]
    return _execute_choices(engine, player_idx, move) if move.decisions else _execute(engine, player_idx, move)
