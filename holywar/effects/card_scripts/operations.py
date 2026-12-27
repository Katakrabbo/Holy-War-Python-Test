"""Shared card operations. Event rules and their costs live in the individual scripts."""

from holywar.core.state import hand_has_space_for_non_innata
from holywar.core.zones import replace_token_return

FIELD = {"attack", "defense", "artifact", "building", "field", "equipment"}
TYPES = {
    "S": "Santo",
    "A": "Artefatto",
    "E": "Edificio",
    "B": "Benedizione",
    "M": "Maledizione",
    "T": "Token",
}


def active(engine, side):
    player = engine.state.players[side]
    equipment = [
        t.split(":", 1)[1]
        for v in player.attack + player.defense
        if v
        for t in engine.state.instances[v].blessed
        if t.startswith("equipped_by:")
    ]
    return [
        u
        for u in equipment
        + player.attack
        + player.defense
        + player.artifacts
        + [player.building]
        + engine.state.flags.get("innate_active_uids", {}).get(str(side), [])
        if u
    ]


def dispatch(engine, event, actor, value=None, **data):
    """Snapshot listeners before resolving an event, including the leaving card itself."""
    from holywar.effects.runtime import runtime_cards

    state = engine.state
    u = data.get("card") or data.get("saint")
    key = "listen:" + event
    pending = []
    # Setup events and continuous modifiers are local to the acting side.
    preparing = state.phase == "preparation"
    if preparing and event in {"on_opponent_saint_enters_field", "both_drawn"}:
        return value
    for side in ((actor,) if preparing else (actor, 1 - actor)):
        listeners = active(engine, side)
        listeners += [
            v for v in state.flags.get("lingering", []) if v in state.players[side].excommunicated
        ]
        if (
            u in state.instances
            and state.instances[u].owner == side
            and event in ("summon_block", "cost")
            and u not in listeners
        ):
            listeners.append(u)
        for uid in listeners:
            script = runtime_cards.get_script(state.instances[uid].effect_name)
            if script and (fn := script.rule_hooks.get(key)):
                pending.append((side, uid, fn))
    if u in state.instances and event in {
        "on_card_sent_to_graveyard",
        "on_this_card_leaves_field",
        "on_card_excommunicated",
        "on_saint_defeated_in_battle",
        "on_saint_defeated_or_destroyed",
        "on_position_changed",
        "on_card_destroyed_on_field",
    }:
        script = runtime_cards.get_script(state.instances[u].effect_name)
        if script and (fn := script.rule_hooks.get(key)) and not any(uid == u for _, uid, _ in pending):
            pending.append((actor, u, fn))
    for side, uid, fn in pending:
        if uid != u and uid not in active(engine, side) and uid not in state.flags.get("lingering", []):
            continue
        ctx = Effect(engine, side, uid, actor, event, data)
        if ctx.disabled(uid) and event not in {"on_this_card_leaves_field", "on_card_sent_to_graveyard"}:
            continue
        stack = engine.__dict__.setdefault("_resolving_rules", set())
        token = (uid, event)
        if token in stack:
            continue
        stack.add(token)
        try:
            with engine.achievements.effect(engine, side, uid):
                result = fn(ctx, value)
            if result is not None:
                value = result
        finally:
            stack.remove(token)
    return value


def emit(engine, event, actor, data):
    state = engine.state
    flags = state.flags
    stamp = [state.turn_number, state.active_player]
    if flags.get("history_stamp") != stamp:
        flags["history_stamp"] = stamp
        flags["rule_history"] = []
    uid = data.get("card") or data.get("saint")
    flags["rule_history"].append([event, actor, uid, data.get("amount", 0), data.get("from_zone")])
    dispatch(engine, event, actor, **data)
    if event == "on_card_drawn" and engine.effect_source:
        marked = flags.setdefault("pair_draws", {})
        key = engine.effect_source
        if marked.get(key) == 1 - actor:
            marked.pop(key)
            dispatch(engine, "both_drawn", actor)
        else:
            marked[key] = actor
    if event in (
        "on_enter_field",
        "on_this_card_leaves_field",
        "on_position_changed",
        "on_card_sent_to_graveyard",
    ):
        update_auras(engine)
    if (
        event == "on_card_destroyed_on_field"
        and data.get("reason") == "effect"
        and (source := data.get("by_whom") or engine.effect_source or flags.get("_runtime_effect_source")) in state.instances
        and state.instances[source].owner != actor
    ):
        respond(engine, "destroy", actor, uid, source=source)
    if event == "on_turn_start":
        for v in flags.pop("mute_next", []):
            flags.setdefault("rule_turn", {})["mute:" + v] = True
    if event == "on_this_card_leaves_field":
        flags.setdefault("persistent_faith", {}).pop(uid, None)
        flags.setdefault("card_memory", {}).pop(uid, None)
        flags.setdefault("card_counters", {}).pop(uid, None)
    if event == "on_turn_end":
        for key in ("return_end", "destroy_end"):
            for target in flags.pop(key, []):
                if target not in state.instances:
                    continue
                side = state.instances[target].owner
                if target in active(engine, side):
                    c = Effect(engine, side, target)
                    (c.take if key == "return_end" else c.destroy)(target)
        for uid, (owner, _) in flags.get("rule_turn", {}).pop("prepared_responses", {}).items():
            engine.send_to_graveyard(owner, uid)
        flags.pop("rule_turn", None)
        flags["rule_history"] = []
        flags.pop("pair_draws", None)


def valid_payment(payment, stock, minimum, maximum):
    return (
        isinstance(payment, dict)
        and all(uid in stock and type(count) is int and 0 <= count <= stock[uid]
                for uid, count in payment.items())
        and minimum <= sum(payment.values()) <= maximum
    )


class Effect:
    def __init__(self, engine, side, uid, actor=None, event="", data=None):
        self.e = engine
        self.i = side
        self.j = 1 - side
        self.u = uid
        self.p, self.q = engine.state.players[side], engine.state.players[1 - side]
        self.cards = engine.state.instances
        self.actor = side if actor is None else actor
        self.mine = self.actor == side
        self.data = data or {}
        self.event = event
        self.x = self.data.get("card") or self.data.get("saint")
        self.amount = self.data.get("amount", 0)
        self.origin = self.data.get("from_zone", "")
        self.flags = engine.state.flags
        self.turn = self.flags.setdefault("rule_turn", {})
        self.mem = self.flags.setdefault("card_memory", {}).setdefault(uid, {})

    def history(self, event, other=False):
        return [
            r
            for r in self.flags.get("rule_history", [])
            if r[0] == event and r[1] == (self.j if other else self.i)
        ]

    def once_key(self, key, shared):
        return (str(self.i) + self.name(self.u) if shared else self.u) + ":" + key

    def once_available(self, key="", shared=False):
        return self.once_key(key, shared) not in self.turn

    def once(self, key="", shared=False):
        k = self.once_key(key, shared)
        if k in self.turn:
            return False
        self.turn[k] = True
        return True

    def disabled(self, u):
        return bool(u and (self.turn.get("mute:" + u) or not self.cards[u].effect_name))

    def name(self, u):
        return self.cards[u].definition.name if u else ""

    def kind(self, u):
        return self.cards[u].definition.card_type if u else ""

    def base(self, u):
        return (self.cards[u].definition.faith or 0) if u else 0

    def power(self, u):
        return (self.cards[u].definition.strength or 0) if u else 0

    def faith(self, u):
        return (self.cards[u].current_faith or 0) if u else 0

    def force(self, u):
        return self.e.get_effective_strength(u) if u else 0

    def rarity(self, u):
        n = str(self.cards[u].definition.crosses)
        return int(n) if n.isdigit() else 11

    def owner(self, u):
        return self.cards[u].owner

    def zone(self, u):
        return self.e._locate_uid_zone(self.owner(u), u) if u else ""

    def iscard(self, u, pattern):
        if not u:
            return False
        if not pattern:
            return True
        if callable(pattern):
            return pattern(u)
        if isinstance(pattern, (list, tuple, set)):
            return any(self.iscard(u, t) for t in pattern)
        if pattern in TYPES:
            return self.kind(u) == TYPES[pattern]
        if pattern.startswith("*"):
            return pattern[1:].casefold() in self.name(u).casefold()
        return pattern == self.name(u) or pattern in self.cards[u].definition.aliases

    def pool(self, zones, pattern=None):
        """Lower case is controller, upper case opponent. s=both ranks, f=entire field."""
        preparing = self.e.state.phase == "preparation"
        if preparing and self.i != self.e.state.active_player:
            return []
        if not isinstance(zones, str):
            return [u for u in zones if self.iscard(u, pattern)
                    and (not preparing or self.owner(u) == self.i)]
        out = []
        for z in zones:
            if preparing and z.isupper():
                continue
            p = self.q if z.isupper() else self.p
            items = {
                "a": p.attack,
                "d": p.defense,
                "s": p.attack + p.defense,
                "r": p.artifacts,
                "b": [p.building],
                "f": p.attack + p.defense + p.artifacts + [p.building],
                "h": p.hand,
                "g": p.graveyard,
                "x": p.excommunicated,
                "w": p.white_deck,
                "l": p.deck,
            }[z.lower()]
            out.extend(u for u in items if self.iscard(u, pattern))
        return list(dict.fromkeys(out))

    def count(self, zones, pattern=None):
        return len(self.pool(zones, pattern))

    def distinct(self, zones, pattern=None):
        return len({self.name(u) for u in self.pool(zones, pattern)})

    def has(self, pattern, zones="f"):
        return bool(self.pool(zones, pattern))

    def ask(self, prompt="Vuoi attivare questo effetto?", default=True):
        from holywar.core.timing import responses_enabled
        if self.event in {"prevent", "on_attack_declared", "before_sin"} and not responses_enabled(self.e, self.i, self.u):
            return False
        fn = getattr(self.e, "choose_effect", None)
        return fn(self.i, self.u, prompt, None) if fn else default

    def pick(self, *args, **kwargs):
        v = self._choose(*args, **kwargs)
        if (
            v
            and self.owner(v) != self.i
            and self.zone(v) in FIELD
            and self.kind(self.u) in ("Santo", "Maledizione")
        ):
            if (
                respond(self.e, "target", self.j, v, source=self.u, curse=self.iscard(self.u, "M"))
                or self.zone(v) not in FIELD
            ):
                return None
        return v

    def pickable(self, uid):
        return not dispatch(self.e, "protected", self.i, False, card=uid, source=self.u)

    def _choose(self, zones, pattern=None, optional=False, other=False, prompt="Scegli una carta"):
        options = self.pool(zones, pattern)
        if not options:
            return None
        options = [u for u in options if self.pickable(u)]
        if not options:
            return None
        if optional and not self.ask(f"Vuoi attivare l’effetto di {self.name(self.u)}?"):
            return None
        selected = self.flags.get("_runtime_selected_target")
        if selected in options:
            return selected
        if selected and selected not in self.cards:
            resolved = self.e.resolve_board_uid(self.i, selected)
            if resolved in options:
                return resolved
        fn = getattr(self.e, "choose_effect", None)
        if fn and len(options) > 1:
            result = fn(self.j if other else self.i, self.u, prompt, options)
            if result in options:
                return result
        return options[0]

    def choose_exactly(self, zones, count, pattern, prompt):
        options = [u for u in self.pool(zones, pattern)
                   if not dispatch(self.e, "protected", self.i, False, card=u, source=self.u)]
        if len(options) < count:
            return []
        chooser = getattr(self.e, "choose_cards", None)
        if chooser:
            return chooser(self.i, self.u, prompt, options, count)
        return self.many(options, count)

    def many(self, zones, n, pattern=None, distinct=False, upto=False):
        result = []
        choices = self.pool(zones, pattern)
        for k in range(min(n, len(choices))):
            u = self.pick(choices, optional=upto and k > 0)
            if not u:
                break
            result.append(u)
            choices = [v for v in choices if v != u and (not distinct or self.name(v) != self.name(u))]
        return result

    def front(self, u):
        for p in (self.p, self.q):
            if u and u in p.defense:
                return p.attack[p.defense.index(u)]

    def back(self, u):
        for p in (self.p, self.q):
            if u and u in p.attack:
                return p.defense[p.attack.index(u)]

    def pair(self, pattern=None):
        a = self.pick([u for u in self.pool("a", pattern) if self.back(u)])
        return [a, self.back(a)] if a else []

    def advance(self, pattern=None, front=None):
        d = self.pick("d", pattern)
        a = self.pick("a", front)
        if d and a:
            return self.swap(a, d)

    def swap(self, a, d):
        if not a or not d or a not in self.p.attack or d not in self.p.defense:
            return None
        x, y = self.p.attack.index(a), self.p.defense.index(d)
        self.p.attack[x], self.p.defense[y] = d, a
        for u, old, new in [(d, "defense", "attack"), (a, "attack", "defense")]:
            self.e._emit_event("on_position_changed", self.i, card=u, from_zone=old, to_zone=new)
        return d

    def sin(self, n, other=True):
        self.e.gain_sin(self.j if other else self.i, n, source=self.i)

    def heal(self, n):
        self.e.reduce_sin(self.i, n)

    def draw(self, n=1, other=False):
        if other and self.e.state.phase == "preparation":
            return 0
        return self.e.draw_cards(self.j if other else self.i, n)

    def inspire(self, n):
        self.p.temporary_inspiration += n

    def buff(self, units, faith=0, strength=0, temp=False):
        for u in list(units) if isinstance(units, (list, tuple)) else [units]:
            if not u or self.zone(u) not in FIELD:
                continue
            card = self.cards[u]
            if strength:
                if temp:
                    self.turn["str:" + u] = self.turn.get("str:" + u, 0) + strength
                else:
                    card.blessed.append("buff_str:" + str(strength))
                if strength < 0:
                    self.e._emit_event(
                        "on_strength_lost", self.owner(u), card=u, amount=-strength, source=self.u
                    )
            if faith and card.current_faith is not None and self.zone(u) in FIELD:
                if faith < 0 and self.e.blocks_faith_loss(u, -faith, self.u):
                    continue
                card.current_faith += faith
                self.e.note_change(u, "faith", faith, self.u)
                if card.current_faith <= 0:
                    self.destroy(u)
        return units

    def destroy(self, u):
        if not u or self.zone(u) not in FIELD:
            return False
        with self.e.credit_effect(self.i, self.u):
            self.e.destroy_any_card(self.owner(u), u)
        return self.zone(u) not in FIELD

    def destroy_all(self, units):
        return sum(self.destroy(u) for u in list(units))

    def detach(self, u):
        p = self.e.state.players[self.owner(u)]
        for row in (p.hand, p.deck, p.white_deck, p.graveyard, p.excommunicated):
            if u in row:
                row.remove(u)

    def move(self, u, dest):
        if not u:
            return None
        side = self.owner(u)
        p = self.e.state.players[side]
        old = self.zone(u)
        if dest == "x":
            from holywar.core.zones import can_excommunicate

            if not can_excommunicate(self.e, u):
                return None
        if old in FIELD and dest == "h" and old != "equipment":
            with self.e.credit_effect(self.i, self.u):
                if not self.e.move_board_card_to_hand(side, u):
                    return None
        else:
            if dest == "h" and (replace_token_return(self.e, u) or not hand_has_space_for_non_innata(p, self.cards)):
                return None
            self.detach(u)
            if dest == "g":
                self.e.send_to_graveyard(side, u, from_zone_override=old)
                if old == "hand" and u != self.u:
                    from holywar.effects.runtime import runtime_cards
                    runtime_cards._maybe_auto_activate_discarded_from_hand_by_effect(self.e, side, u, self.u)
            elif dest == "x":
                self.e.excommunicate_card(side, u, from_zone_override=old)
            else:
                if old in FIELD:
                    from holywar.core.zones import cleanup_equipment_links_on_leave_field

                    cleanup_equipment_links_on_leave_field(self.e, u)
                    self.e._remove_from_board(p, u)
                    self.e._reset_card_runtime_state(u)
                if dest == "h":
                    p.hand.append(u)
                elif dest == "top":
                    p.deck.append(u)
                else:
                    p.deck.insert(0, u)
                if old in FIELD:
                    self.e._emit_event("on_this_card_leaves_field", side, card=u, destination=dest)
        if dest == "h":
            self.e._emit_event("on_to_hand", side, card=u, from_zone=old)
        return u

    def take(self, u):
        return self.move(u, "h")

    def send(self, u):
        return self.move(u, "g")

    def ban(self, u):
        return self.move(u, "x")

    def bottom(self, u):
        return self.move(u, "bottom")

    def top(self, u):
        return self.move(u, "top")

    def move_many(self, units, dest):
        return [u for u in list(units) if self.move(u, dest)]

    def discard(self, pattern=None):
        return self.send(self.pick("h", pattern, prompt="Scegli una carta da mandare al cimitero"))

    def search(self, pattern, zones="l", dest="h", position=None):
        u = self.pick(zones, pattern)
        if u:
            if "l" in zones:
                self.e.state.log(f"{self.name(self.u)}: {self.name(u)}.")
            u = self.summon(u, position) if dest == "f" else self.move(u, dest)
        if "l" in zones:
            self.shuffle()
        return u

    def shuffle(self):
        self.e.rng.shuffle(self.p.deck)

    def summon_candidates(self, zones, pattern, position=None):
        """Check legal destinations without prompting or moving cards."""
        def fits(uid):
            kind = self.kind(uid)
            if kind == "Edificio":
                return not self.p.building
            if kind == "Artefatto":
                return None in self.p.artifacts
            if kind not in ("Santo", "Token"):
                return False
            if position == "defense":
                return any(a and not d for a, d in zip(self.p.attack, self.p.defense))
            if position == "attack":
                return None in self.p.attack
            return None in self.p.attack or None in self.p.defense

        return [
            u for u in self.pool(zones, pattern)
            if fits(u)
            and self.pickable(u)
            and not dispatch(self.e, "summon_block", self.i, False, card=u, source=self.u, from_zone=self.zone(u))
        ]

    def summon(self, u, position=None):
        if not u:
            return None
        from holywar.effects.runtime import runtime_cards

        side = self.i
        old = self.zone(u)
        if old in FIELD:
            return None
        kind = self.kind(u)
        if dispatch(self.e, "summon_block", side, False, card=u, source=self.u, from_zone=old):
            return None
        if kind == "Edificio":
            if self.p.building:
                return None
            zone, k = "building", 0
        elif kind == "Artefatto":
            zone, k = "artifact", self.e.effect_artifact_slot(side, u, list(range(len(self.p.artifacts))))
        elif kind in ("Santo", "Token"):
            if position:
                zone = position
                options = self.e.empty_slots(side, zone)
                if zone == "defense":
                    options = [i for i in options if self.p.attack[i]]
                if not options:
                    return None
                slots = [zone[0] + str(i + 1) for i in options]
                fn = self.e.choose_summon_slot
                choice = fn(side, u, slots) if fn and len(slots) > 1 else None
                k = options[slots.index(choice)] if choice in slots else options[0]
            else:
                zone, k = self.e.effect_position(side, u)
        else:
            return None
        if k is None:
            return None
        if respond(self.e, "summon", self.j, u, from_zone=old):
            return None
        if not self.e.place_card_from_uid(side, u, zone, k):
            return None
        self.detach(u)
        self.cards[u].current_faith = self.cards[u].definition.faith
        self.e._emit_event("on_enter_field", side, card=u, from_zone=old)
        if kind in ("Santo", "Token"):
            self.e._emit_event("on_summoned_from_" + old, side, card=u)
            if kind == "Token":
                self.e._emit_event("on_token_summoned", side, token=u, summoner=side)
            else:
                self.e._emit_event("on_opponent_saint_enters_field", self.j, saint=u)
        runtime_cards.resolve_enter(self.e, side, u)
        return u

    def call(self, pattern, zones="hg", position=None):
        return self.search(pattern, zones, "f", position)

    def peek(self, n):
        return list(reversed(self.p.deck[-n:])) if n else []

    def order(self, units, top=True):
        remaining = list(units)
        choose_order = getattr(self.e, "choose_order", None)
        if choose_order and len(remaining) > 1:
            order = choose_order(self.i, self.u, remaining, top)
            self.move_many(reversed(order) if top else order, "top" if top else "bottom")
            return
        order = []
        while remaining:
            u = self.pick(remaining, prompt="Scegli la prossima carta in ordine di pescata")
            if not u:
                break
            remaining.remove(u)
            order.append(u)
        self.move_many(reversed(order) if top else order, "top" if top else "bottom")

    def reveal(self, n, pattern=None, count=1, distinct=False, dest="bottom"):
        units = self.peek(n)
        selected = self.many(units, count, pattern, distinct, True)
        taken = self.move_many(selected, "h")
        self.move_many([u for u in units if u not in taken], dest)
        return taken

    def counters(self, u, kind):
        return self.flags.get("card_counters", {}).get(u, {}).get(kind, 0)

    def add(self, u, kind, n=1):
        if not u or n <= 0:
            return
        n = dispatch(self.e, "counter_amount", self.i, n, card=u, kind=kind)
        data = self.flags.setdefault("card_counters", {}).setdefault(u, {})
        data[kind] = data.get(kind, 0) + n
        self.e._emit_event("on_counter_added", self.i, card=u, kind=kind, amount=n)

    def total(self, kind, units=None):
        return sum(self.counters(u, kind) for u in (self.pool("r") if units is None else units))

    def spend(self, kind, n, units=None, *, minimum=None):
        """Spend a fixed cost or a chosen amount in [minimum, n]. Return the amount paid."""
        units = self.pool("r") if units is None else units
        low = n if minimum is None else max(1, minimum)
        if n <= 0 or low > n or self.total(kind, units) < low:
            return 0
        stock = {u: self.counters(u, kind) for u in units
                 if self.counters(u, kind) > 0 and self.pick([u])}
        if sum(stock.values()) < low:
            return 0
        n = min(n, sum(stock.values()))
        choose = getattr(self.e, "choose_counters", None)
        payment = None
        if choose and (len(stock) > 1 or low < n):
            payment = choose(self.i, self.u, kind, stock, low, n)
        if payment is None:
            amount = max(low, self.number(n)) if low < n else n
            payment = {}
            for uid, available in stock.items():
                payment[uid] = min(amount, available)
                amount -= payment[uid]
                if not amount:
                    break
        if not valid_payment(payment, stock, low, n):
            return 0
        paid = sum(payment.values())
        for uid, count in payment.items():
            self.flags["card_counters"][uid][kind] -= count
        self.e._emit_event("on_counter_removed", self.i, card=self.u, kind=kind, amount=paid)
        return paid

    def number(self, n):
        if n < 1:
            return 0
        fn = getattr(self.e, "choose_number", None)
        return fn(self.i, self.u, n) if fn and n > 1 else n

    def extra(self, u):
        if u:
            self.cards[u].blessed.append(f"extra_attack_turn:{self.e.state.turn_number}")

    def equip(self, u):
        if not u:
            return
        self.detach(self.u)
        self.cards[self.u].blessed.append("equipped_to:" + u)
        self.cards[u].blessed.append("equipped_by:" + self.u)
        self.e._emit_event("on_player_equips_card", self.i, equipment=self.u, target=u)

    def host(self, u):
        return (
            next((t.split(":", 1)[1] for t in self.cards[u].blessed if t.startswith("equipped_to:")), None)
            if u
            else None
        )

    def play(self, u, exile=False):
        if not u:
            return
        from holywar.effects.runtime import runtime_cards

        if not runtime_cards.can_play(self.e, self.i, u)[0]:
            return
        self.detach(u)
        self.e._emit_play_events(self.i, u, self.kind(u).lower(), None)
        self.e._resolve_quick_play_from_hand(self.i, u, None)
        if exile and self.zone(u) == "graveyard":
            self.ban(u)

    def target(self):
        k = self.data.get("target_slot")
        return (
            self.e.state.players[1 - self.actor].attack[k]
            if isinstance(k, int) and 0 <= k < 3
            else self.data.get("target")
        )

    def attacks(self, u):
        return self.turn.get("attacks:" + u, 0)

    def advanced(self, pattern=None):
        return any(
            r[4] == "defense" and self.iscard(r[2], pattern) for r in self.history("on_position_changed")
        )

    def played(self, pattern):
        return any(self.iscard(r[2], pattern) for r in self.history("on_card_played"))

    def mute(self, u, extra=0):
        if u:
            self.turn["mute:" + u] = True
            if extra:
                self.flags.setdefault("mute_next", []).append(u)

    def paid_call(self, u, cost):
        if self.p.inspiration + self.p.temporary_inspiration >= cost and self.ask(
            f"Evocare {self.name(u)} per {cost} Ispirazione?"
        ):
            if self.summon(u):
                self.e._spend_inspiration_for_cost(self.i, cost)

    def exchange(self, a, b):
        if not a or not b:
            return
        if self.zone(a) != self.zone(b):
            return self.swap(a, b) or self.swap(b, a)
        row = self.p.attack if a in self.p.attack else self.p.defense
        i, j = row.index(a), row.index(b)
        row[i], row[j] = b, a
        return b

    def summon_many(self, units, position=None, exhaust=False):
        for v in units:
            if self.summon(v, position) and exhaust:
                self.cards[v].exhausted = True

    def types(self, zones, n, upto=False):
        a = []
        for i in range(n):
            u = self.pick(zones, lambda v: self.kind(v) not in map(self.kind, a), upto and i > 0)
            if not u:
                break
            a.append(u)
        return a

    def token(self, name):
        if self.has(name, "w"):
            return self.call(name, "w")
        from holywar.effects.runtime import runtime_cards

        return runtime_cards._summon_generated_token(self.e, self.i, name)

    def ban_top(self):
        if not self.p.deck:
            return
        a = dispatch(self.e, "ban_top", self.i, None)
        if a:
            self.turn["bottom:" + a] = True
        return self.ban(a or self.p.deck[-1])

    def as_source(self, u):
        return Effect(self.e, self.i, u)

    def equipped(self, pattern):
        return [v for v in self.cards if self.iscard(v, pattern) and self.host(v) in self.pool("s")]

    def attach(self, u, f, s):
        if not u:
            return
        log = self.flags.setdefault("equipment_history", {})
        self.turn.setdefault("hosts:" + self.u, []).append(u)
        self.equip(u)
        self.buff(u, f, s)
        log[self.u] = u

    def receives(self, pattern):
        return self.mine and self.iscard(self.data["equipment"], pattern) and self.data["target"] == self.u

    def changed(self, pattern):
        v = self.data["equipment"]
        old = self.flags.get("equipment_history", {}).get(v)
        return self.mine and self.iscard(v, pattern) and old and old != self.data["target"]

    def passes(self, pattern):
        return self.changed(pattern) and self.flags["equipment_history"][self.data["equipment"]] == self.u

    def together(self, pattern, a, b):
        return any(
            self.iscard(v, pattern) and all(self.has(t, self.turn.get("hosts:" + v, [])) for t in (a, b))
            for v in self.cards
        )

    def react(self, target):
        if self.u not in self.p.hand and self.u not in self.turn.get("prepared_responses", {}):
            return
        if "offers" in self.data:
            self.data["offers"][self.u] = target
            return
        if not self.ask("Vuoi giocare " + self.name(self.u) + "?"):
            return
        old = self.turn.get("reaction")
        self.turn["reaction"] = (self.u, target)
        try:
            self.play(self.u)
        finally:
            if old is None:
                self.turn.pop("reaction", None)
            else:
                self.turn["reaction"] = old

    def reaction(self):
        pair = self.turn.get("reaction")
        return pair[1] if pair and pair[0] == self.u else None

    def cancel(self):
        self.turn["cancelled"] = True

    def save(self, u, minimum=1):
        self.cards[u].current_faith = max(minimum, self.faith(u))
        return True

    def types_match(self, u, kind):
        return self.kind(u) == kind

    def as_side(self, side):
        return Effect(self.e, side, self.u)

    def transfer(self, kind, double=False):
        first = self.pick("r", lambda v: self.counters(v, kind) > 0)
        second = self.pick("r", lambda v: v != first)
        if not first or not second:
            return 0
        n = self.counters(first, kind)
        data = self.flags["card_counters"]
        data[first][kind] = 0
        other = data.setdefault(second, {})
        other[kind] = other.get(kind, 0) + n
        if double:
            self.add(second, kind, n)
        return n

    def collect(self, kind, target):
        n = self.total(kind)
        for unit in self.pool("r"):
            self.flags.setdefault("card_counters", {}).setdefault(unit, {})[kind] = 0
        self.flags["card_counters"][target][kind] = n

    def distribute(self, kind, n):
        for _ in range(n):
            self.add(self.pick("r"), kind)

    def decay(self):
        for v in self.pool("f"):
            for kind, n in list(self.flags.get("card_counters", {}).get(v, {}).items()):
                if n:
                    self.spend(kind, 1, [v])
                    break

    def steal(self, u):
        if not u:
            return
        z, k = self.e.effect_position(self.i, u)
        if k is None:
            return
        self.e._remove_from_board(self.q, u)
        getattr(self.p, z)[k] = u
        self.cards[u].blessed.append("grave_to_owner:" + str(self.j))
        self.cards[u].owner = self.i
        self.buff(u, 0, self.power(u) - self.force(u))

    def split_search(self, pattern):
        a = self.pick("l", pattern, prompt="Aggiungi alla mano")
        if self.take(a):
            self.send(
                self.pick(
                    "l",
                    lambda v: self.iscard(v, pattern) and self.name(v) != self.name(a),
                    prompt="Manda al cimitero",
                )
            )
        self.shuffle()

    def choose_top(self, n, discard=False):
        cards = self.peek(n)
        a = self.take(self.pick(cards))
        if a:
            cards.remove(a)
        if discard:
            b = self.send(self.pick(cards))
            if b:
                cards.remove(b)
        self.order(cards)

    def redirect(self, n):
        self.flags["redirecting"] = True
        try:
            self.sin(n)
        finally:
            self.flags.pop("redirecting", None)

    def enemy_curse(self):
        return not self.mine and self.iscard(self.data.get("source"), "M")

    def battle_bonus(self, u, n):
        self.turn["battle:" + u] = self.turn.get("battle:" + u, 0) + n

    def replace_front(self, a, b):
        idx = self.p.attack.index(a)
        back = self.p.defense[idx]
        self.p.defense[idx] = None
        try:
            if self.take(a):
                self.detach(b)
                self.e._handle_saint_play(self.i, self.i, b, "attack", idx)
        finally:
            self.p.defense[idx] = back


def respond(engine, event, side, card: str | None, **data):
    """Suspend the event, offer only legal reactions, and isolate nested counters."""
    from holywar.core.timing import responses_enabled, response_event
    from holywar.effects.runtime import runtime_cards

    state = engine.state
    turn = state.flags.setdefault("rule_turn", {})
    enabled = responses_enabled(engine, side)
    pending = turn.get("prepared_responses", {})
    prepared = [uid for uid, (owner, _) in pending.items() if owner == side]
    if not enabled and not prepared:
        return False
    if event in {"sin", "before_destroy"}:
        if not any((s := runtime_cards.get_script(state.instances[u].effect_name))
                   and response_event(s) == event for u in state.players[side].hand):
            return False
    previous = turn.pop("cancelled", False)
    # A nested response must not erase the parent effect's targeting context.
    keys = ("_runtime_source_card", "_runtime_selected_target", "_runtime_selected_target_sequence",
            "_runtime_action_index", "_runtime_effect_source", "_runtime_pending_mode", "_runtime_selected_option")
    context = {k: state.flags[k] for k in keys if k in state.flags}
    prior_reaction = turn.get("reaction")
    hand = state.players[side].hand
    offers = {}
    try:
        candidates = active(engine, side) + list(hand) if enabled else []
        saves = set()
        for uid in prepared + candidates:
            inst = state.instances[uid]
            script = runtime_cards.get_script(inst.effect_name)
            timing = script.chain_event if uid in prepared else response_event(script)
            if timing != event and not (timing == "spell" and event == "curse"):
                continue
            handler = script.rule_hooks.get("listen:reaction_" + timing)
            if uid in pending and not handler and pending[uid][1] in (None, card):
                offers[uid] = card
            if handler:
                ctx = Effect(engine, side, uid, 1 - side, event, dict(card=card, offers=offers, **data))
                if not ctx.disabled(uid):
                    with engine.achievements.effect(engine, side, uid):
                        handler(ctx, None)
            if handler or uid in pending:
                if uid in pending and uid in offers:
                    from holywar.core.card_play import finish_quick_effect
                    target = offers.pop(uid)
                    pending.pop(uid)
                    turn["reaction"] = (uid, target)
                    finish_quick_effect(engine, side, uid, target)
                if turn.get("cancelled"):
                    return True
                continue
            if uid not in hand:
                continue
            requirements = script.play_requirements if script else {}
            if event != "before_destroy" or not requirements.get("quick_play_excommunicate_self"):
                if requirements.get("first_attack_only") and not data.get("first"):
                    continue
                if requirements.get("discard_for_response") and len(hand) < 2:
                    continue
                offers[uid] = card
            else:
                saves.add(uid)
                from holywar.core.zones import can_excommunicate
                if can_excommunicate(engine, uid) and not dispatch(engine, "protected", side, False, card=card, source=uid):
                    offers[uid] = card

        while offers:
            legal = []
            for uid, target in offers.items():
                if uid not in hand:
                    continue
                turn["reaction"] = (uid, target)
                if uid in saves or runtime_cards.can_play(engine, side, uid, target)[0]:
                    legal.append(uid)
            if not legal:
                break
            choose = getattr(engine, "choose_response", None)
            if choose:
                selected = choose(side, event, card if card in state.instances else legal[0], legal)
            else:
                selected = next((u for u in legal if Effect(engine, side, u).ask(
                    "Vuoi giocare " + state.instances[u].definition.name + "?")), None)
            if selected not in legal:
                break
            target = offers.pop(selected)
            turn["reaction"] = (selected, target)
            if selected in saves:
                hand.remove(selected)
                engine.excommunicate_card(side, selected, from_zone_override="hand")
                victim = state.instances[card]
                victim.current_faith = max(1, victim.current_faith or 0)
                state.log(f"{state.instances[selected].definition.name} annulla la distruzione di {victim.definition.name}.")
                return True
            selected_script = runtime_cards.get_script(state.instances[selected].effect_name)
            if selected_script.play_requirements.get("discard_for_response"):
                choices = [u for u in hand if u != selected]
                if not choices:
                    continue
                choose_cost = getattr(engine, "choose_effect", None)
                cost = choices[0]
                if choose_cost and len(choices) > 1:
                    cost = choose_cost(side, selected, "Scegli una carta da scartare.", choices)
                if cost not in choices:
                    continue
                hand.remove(cost)
                engine.send_to_graveyard(side, cost, from_zone_override="hand")
            # The target belongs to this event. It cannot be changed by the client.
            if selected not in hand:
                continue
            engine.quick_play(side, hand.index(selected), target)
            if turn.get("cancelled"):
                return True
        return False
    finally:
        if prior_reaction is None:
            turn.pop("reaction", None)
        else:
            turn["reaction"] = prior_reaction
        turn["cancelled"] = previous
        if not state.flags.get("_runtime_waiting_for_reveal"):
            for key in keys:
                if key not in context:
                    state.flags.pop(key, None)
            state.flags.update(context)


def update_auras(engine):
    flags = engine.state.flags
    bonuses = flags.setdefault("persistent_faith", {})
    for i in range(2):
        if engine.state.phase == "preparation" and i != engine.state.active_player:
            continue
        for u in engine.all_saints_on_field(i):
            value = dispatch(engine, "aura", i, 0, card=u)
            delta = value - bonuses.get(u, 0)
            if delta:
                card = engine.state.instances[u]
                card.current_faith = (card.current_faith or 0) + delta
                bonuses[u] = value


def requirement(engine, side, uid, event="require"):
    from holywar.effects.runtime import runtime_cards

    script = runtime_cards.get_script(engine.state.instances[uid].effect_name)
    handler = script.rule_hooks.get("listen:" + event) if script else None
    return not handler or handler(Effect(engine, side, uid), None)
