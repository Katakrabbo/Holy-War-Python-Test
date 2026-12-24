"""Run a reproducible CPU duel with quick responses via python -m scripts.ai_duel."""
import argparse
from pathlib import Path
from time import perf_counter

from holywar.web import WebGameSession, available_premade_decks
from holywar.ai.simple_ai import choose_action


def duel(left, right, seed, turns, *, players=(choose_action, choose_action)):
    cards = Path(__file__).resolve().parents[1] / "holywar/data/cards.json"
    session = WebGameSession(cards, seed=seed, autoload=False)
    decks = {uid: name for uid, _, name in available_premade_decks()}
    print(decks[left], "vs", decks[right], seed, flush=True)
    session._is_ai_player = lambda side: True
    session.new_game(dict(mode="ai", player_deck=left, opponent_deck=right))
    engine = session.engine
    state = engine.state
    for turn in range(turns):
        start = perf_counter()
        if turn:
            session._start_next_turn()
        session._settle_ai_runtime_choices()
        side = state.active_player
        actions = replies = 0
        while state.winner is None and state.active_player == side:
            if session.chain_active:
                actor = session.chain_priority_idx
                options = session._quick_hand_indexes(actor)
                result = players[actor](engine, actor, engine.rng, quick=options)
                if result.message == "AI passa.":
                    session._chain_pass()
                else:
                    replies += 1
                    session._after_quick_response(actor)
                if replies > 64:
                    raise RuntimeError("Chain did not resolve")
            elif actions < 24:
                result = players[side](engine, side, engine.rng)
                if result.message == "AI passa.":
                    break
                actions += 1
                session._settle_ai_runtime_choices()
                session._start_chain(side)
            else:
                break
            if not result.ok:
                raise RuntimeError(result.message)
            session._settle_ai_runtime_choices()
        if state.winner is None and state.active_player == side:
            engine.end_turn()
            session._settle_ai_runtime_choices()
        print(turn, side, actions, replies, [p.sin for p in state.players],
              round(perf_counter() - start, 2), state.winner, flush=True)
        if state.winner is not None:
            break
    return state


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--turns", type=int, default=40)
    duel(**vars(parser.parse_args()))
