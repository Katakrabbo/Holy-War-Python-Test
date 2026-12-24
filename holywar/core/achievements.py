"""Match-only observations. Never stored in rule flags or used to resolve effects."""
from contextlib import contextmanager
from functools import wraps


def track_sequence(run):
    @wraps(run)
    def tracked(self, engine, owner_idx, source_uid, *args, **kwargs):
        with engine.achievements.effect(engine, owner_idx, source_uid):
            return run(self, engine, owner_idx, source_uid, *args, **kwargs)
    return tracked


def field(player):
    return {uid for uid in (*player.attack, *player.defense, *player.artifacts, player.building) if uid}


class MatchAchievements:
    def __init__(self, records):
        self.records = records
        self.stays = {}
        self.turn_sin = {}
        self.source = None
        self.battle = None
        for row in records:
            row.update(summonedSaints=0, revived=0, whiteSummons=0, enemyExiled=0,
                       longestStay=0, attackDeclarations=0, strengthGap=0, wipeSize=0)

    def event(self, engine, event, seat, payload):
        uid = payload.get("card")
        if event == "on_enter_field":
            inst = engine.state.instances.get(uid)
            if not inst:
                return
            row = self.records[seat]
            if str(inst.definition.crosses).strip().lower() in {"white", "croce bianca"}:
                row["whiteSummons"] += 1
            if inst.definition.card_type.lower() == "santo":
                row["summonedSaints"] += 1
                if payload.get("from_zone") == "graveyard":
                    row["revived"] += 1
                self.stays.pop(uid, None)
        elif event == "on_this_card_leaves_field":
            self.stays.pop(uid, None)
        elif event == "on_card_excommunicated":
            self.exile(engine, uid)
        elif event == "on_this_card_destroyed" and self.battle and payload.get("reason") == "battle":
            actor, attacker, target, gap = self.battle
            if target == uid and payload.get("by_whom") == attacker:
                row = self.records[actor]
                row["strengthGap"] = max(row["strengthGap"], gap)

    def exile(self, engine, uid):
        actor = self.source[0] if self.source else engine.effect_controller
        inst = engine.state.instances.get(uid)
        if inst and actor in (0, 1) and inst.owner != actor:
            self.records[actor]["enemyExiled"] += 1

    def end_turn(self, state):
        # A promotion from defence to attack is still the same continuous stay.
        current = {}
        for seat, player in enumerate(state.players):
            for uid in player.attack + player.defense:
                if uid and state.instances[uid].definition.card_type.lower() == "santo":
                    current[uid] = self.stays.get(uid, 0) + 1
                    row = self.records[seat]
                    row["longestStay"] = max(row["longestStay"], current[uid])
        self.stays = current

    @contextmanager
    def effect(self, engine, seat, source):
        previous = self.source
        if not source or (previous and previous[:2] == (seat, source)):
            yield
            return
        players = engine.state.players
        before = [field(p) for p in players]
        size = min(map(len, before))
        frame = [seat, source, False]
        self.source = frame
        try:
            yield
            if size >= 5 and not frame[2] and not any(field(p) for p in players):
                row = self.records[seat]
                row["wipeSize"] = max(row["wipeSize"], sum(map(len, before)))
        finally:
            self.source = previous
            # Never combine separate triggered removals into one board wipe.
            if previous and any(cards - field(p) for cards, p in zip(before, players)):
                previous[2] = True
