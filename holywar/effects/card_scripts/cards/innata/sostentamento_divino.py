CARD_NAME = "Sostentamento divino"


def when_on_turn_start(c, value):
    if not c.mine:
        return
    c.p.inspiration = max(0, c.p.inspiration - 4)


def when_payment(c, value):
    if not c.mine or not value:
        return
    n = min(c.total("Nettare"), (value + 1) // 2)
    available = c.p.inspiration + c.p.temporary_inspiration
    if n and value <= available + 2 * n and c.ask("Usare Nettare per pagare?"):
        used = max(c.number(n), (value - available + 1) // 2)
        if c.spend("Nettare", used):
            return max(0, value - 2 * used)


def when_budget(c, value):
    if c.mine:
        return value + 2 * c.total("Nettare")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {
    "listen:on_turn_start": when_on_turn_start,
    "listen:payment": when_payment,
    "listen:budget": when_budget,
}
