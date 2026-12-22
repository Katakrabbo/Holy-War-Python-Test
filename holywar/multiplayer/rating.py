"""Local seasonal rating. Results are computed by the host for both seats."""
DIVISIONS = [f"{name} {level}" for name in ("Bronzo", "Argento", "Oro", "Platino", "Diamante")
             for level in (3, 2, 1)] + ["Maestro 2", "Maestro 1", "Profeta"]
LADDER = [{"name": name, "floor": min(i * 60, 1000)} for i, name in enumerate(DIVISIONS)]


def rating_change(rating: int, opponent: int, won: bool, surrendered: bool, dealt: int, received: int) -> dict:
    gap = max(-800, min(800, opponent - rating))
    expected = 1 / (1 + 10 ** (gap / 400))
    performance = (dealt - received) / max(30, dealt + received)
    if won:
        change = max(5, round(12 + 30 * (1 - expected) + 5 * performance))
    else:
        severity = 0.45 + min(1, rating / 1000)
        loss = max(4, round((9 + 25 * expected - 5 * performance) * severity))
        change = -loss * (3 if surrendered else 1)
    after = max(0, rating + change)
    return {"before": rating, "after": after, "delta": after - rating}
