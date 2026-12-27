"""Scenarios for the expanded catalogue. All tests run the real rules and zone handlers."""

from dataclasses import replace
from pathlib import Path
from holywar.core.engine import GameEngine, initial_match_flags
from holywar.core.state import GameState, PlayerState, CardInstance
from holywar.data.importer import load_cards_json
from holywar.effects.runtime import runtime_cards
from holywar.effects.card_scripts.operations import Effect, dispatch, respond

CARDS = {c.name: c for c in load_cards_json(Path("holywar/data/cards.json"))}


class Duel:
    def __init__(self, name, zone=""):
        self.p, self.q = PlayerState.empty("A"), PlayerState.empty("B")
        self.e = GameEngine(
            GameState([self.p, self.q], {}, 0, 2, "main", 2, flags=initial_match_flags()), seed=8
        )
        self.p.inspiration = 50
        self.p.sin = 40
        self.q.sin = 10
        for _ in range(10):
            self.put("l", "Cura")
            self.put("L", "Cura")
        self.u = self.put(
            zone
            or {"Santo": "a", "Artefatto": "r", "Edificio": "b", "Innata": "i"}.get(
                CARDS[name].card_type, "h"
            ),
            name,
        )
        self.c = Effect(self.e, 0, self.u)

    def put(self, zone, name=None):
        side = int(zone.isupper())
        p = self.e.state.players[side]
        z = zone.lower()
        uid = "test" + str(len(self.e.state.instances))
        if name:
            card = replace(CARDS[name])
        else:
            card = replace(
                CARDS["Seguace"],
                name="Test",
                faith=12,
                strength=6,
                card_type={"r": "Artefatto", "b": "Edificio"}.get(z, "Santo"),
            )
        self.e.state.instances[uid] = CardInstance(uid, card, side, card.faith)
        if z in "adr":
            row = {"a": p.attack, "d": p.defense, "r": p.artifacts}[z]
            row[row.index(None)] = uid
        elif z == "b":
            p.building = uid
        elif z == "i":
            self.e.state.flags["innate_active_uids"][str(side)].append(uid)
        else:
            {"h": p.hand, "g": p.graveyard, "l": p.deck, "x": p.excommunicated, "w": p.white_deck}[
                z
            ].append(uid)
        return uid

    def play(self, uid=None):
        uid = uid or self.u
        kind = self.c.kind(uid)
        dest = "a" + str(self.p.attack.index(None) + 1) if kind == "Santo" else None
        if kind == "Innata":
            self.e.state.phase = "preparation"
        result = self.e.play_card(0, self.p.hand.index(uid), dest)
        assert result.ok, result.message

    def activate(self):
        u = self.u
        slot = "innate" + u
        for prefix, row in (
            ("a", self.p.attack),
            ("d", self.p.defense),
            ("r", self.p.artifacts),
            ("b", [self.p.building]),
        ):
            if u in row:
                slot = prefix + str(row.index(u) + 1) if prefix != "b" else "b"
        if self.c.host(u):
            slot = "equipment" + u
        result = self.e.activate_ability(0, slot)
        assert result.ok, result.message

    def promote(self):
        self.c.swap(self.p.attack[0], self.u)

    def emit(self, event, card=None, side=0, **data):
        self.e._emit_event(event, side, card=card or self.u, **data)

    def hit(self, attacker=None, defender=None):
        a = attacker or self.u
        side = self.c.owner(a)
        self.e.state.active_player = side
        row = self.e.state.players[side].attack
        target = self.e.state.players[1 - side].attack.index(defender) if defender else None
        result = self.e.attack(side, row.index(a), target)
        assert result.ok, result.message

    def check(self):
        seen = []
        for p in (self.p, self.q):
            for row in [
                p.hand,
                p.deck,
                p.graveyard,
                p.excommunicated,
                p.attack,
                p.defense,
                p.artifacts,
                [p.building],
            ]:
                seen.extend(u for u in row if u)
            assert p.sin >= 0
        assert len(set(seen)) == len(seen), seen


def test_purificazione_del_tempio():
    d = Duel("Purificazione del Tempio", "")
    q = d.q
    d.put("b", None)
    b = d.put("R", None)
    d.play()
    assert b in q.hand
    d.check()


def test_il_buon_samaritano():
    d = Duel("Il buon Samaritano", "")
    c = d.c
    p = d.p
    a = d.put("a", None)
    d.play()
    assert c.faith(a) == 17 and p.sin == 35
    d.check()


def test_traghettatore_del_guado():
    d = Duel("Traghettatore del Guado", "")
    q = d.q
    e = d.e
    a = d.put("H", None)
    dispatch(e, "both_drawn", 0)
    assert a in q.deck
    d.check()


def test_pescatore_del_fiume_pu():
    d = Duel("Pescatore del Fiume Pu", "d")
    c = d.c
    e = d.e
    u = d.u
    d.put("a", None)
    dispatch(e, "both_drawn", 0)
    assert c.faith(u) == c.base(u) + 4
    d.check()


def test_discepola_del_non_agire():
    d = Duel("Discepola del Non-Agire", "")
    p = d.p
    a = d.put("g", "Mano che Cede")
    d.emit("on_turn_end")
    assert a in p.hand
    d.check()


def test_wang_bi_interprete_del_vuoto():
    d = Duel("Wang Bi, interprete del Vuoto", "h")
    c = d.c
    a = d.put("R", None)
    d.put("H", None)
    d.play()
    assert c.disabled(a)
    d.check()


def test_liezi_cavaliere_del_vento():
    d = Duel("Liezi, cavaliere del vento", "")
    q = d.q
    a = d.put("A", "Huginn")
    d.activate()
    assert a in q.hand
    d.check()


def test_flauto_di_han_xiangzi():
    d = Duel("Flauto di Han Xiangzi", "")
    c = d.c
    p = d.p
    a = d.put("h", "Li Tieguai")
    c.send(a)
    assert p.deck[-1] == a
    d.check()


def test_loto_di_he_xian_gu():
    d = Duel("Loto di He Xian'gu", "")
    c = d.c
    a = d.put("a", "Li Tieguai")
    d.activate()
    assert c.faith(a) == c.base(a) + 2
    d.check()


def test_cesto_di_lan_caihe():
    d = Duel("Cesto di Lan Caihe", "")
    p = d.p
    a = d.put("g", "Li Tieguai")
    b = d.put("h", "Acqua")
    d.activate()
    assert a in p.hand and b in p.deck
    d.check()


def test_acqua_che_non_contende():
    d = Duel("Acqua che non contende", "")
    c = d.c
    a = d.put("a", None)
    b = d.put("A", None)
    d.play()
    d.hit(b, a)
    assert c.faith(a) == 10
    d.check()


def test_sogno_della_farfalla():
    d = Duel("Sogno della farfalla", "")
    p = d.p
    a = d.put("d", None)
    d.play()
    assert a in p.hand
    d.check()


def test_il_pieno_si_svuota():
    d = Duel("Il pieno si svuota", "")
    c = d.c
    a = d.put("A", None)
    d.put("H", None)
    d.put("H", None)
    d.put("H", None)
    d.play()
    assert c.faith(a) == 8
    d.check()


def test_erosione_della_roccia():
    d = Duel("Erosione della roccia", "")
    q = d.q
    d.put("h", "Li Tieguai")
    b = d.put("R", "Acqua")
    d.put("g", "He Xian'gu")
    d.put("g", "Lan Caihe")
    d.play()
    assert b in q.graveyard
    d.check()


def test_otto_immortali_attraversano_il_mare():
    d = Duel("Otto Immortali attraversano il mare", "")
    p = d.p
    d.put("a", "Li Tieguai")
    d.put("a", "Lan Caihe")
    t = d.put("g", "He Xian'gu")
    d.play()
    assert t in p.hand
    d.check()


def test_ritorno_alla_radice():
    d = Duel("Ritorno alla radice", "")
    p = d.p
    q = d.q
    a = d.put("R", None)
    d.play()
    assert q.deck[0] == a and len(p.hand) == 1
    d.check()


def test_diecimila_cose_un_solo_soffio():
    d = Duel("Diecimila cose, un solo soffio", "")
    p = d.p
    d.put("a", "Guardiano dello Yin")
    d.put("a", "Guardiana dello Yang")
    d.play()
    assert p.sin == 30 and len(p.hand) == 5
    d.check()


def test_scudiero_del_fiordo():
    d = Duel("Scudiero del fiordo", "d")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("a", None)
    c.send(a)
    assert u in p.attack and c.faith(u) == 3
    d.check()


def test_rematore_della_lunga_nave():
    d = Duel("Rematore della lunga nave", "h")
    p = d.p
    d.put("a", None)
    b = d.put("d", None)
    d.play()
    assert b in p.attack
    d.check()


def test_einherjar_della_lancia():
    d = Duel("Einherjar della lancia", "d")
    c = d.c
    d.put("a", None)
    b = d.put("A", None)
    d.promote()
    assert c.faith(b) == 9
    d.check()


def test_einherjar_dello_scudo():
    d = Duel("Einherjar dello scudo", "d")
    c = d.c
    a = d.put("a", None)
    b = d.put("A", None)
    d.hit(b, a)
    assert c.faith(a) == 7
    d.check()


def test_einherjar_della_scure():
    d = Duel("Einherjar della scure", "d")
    c = d.c
    d.put("a", None)
    b = d.put("R", None)
    d.promote()
    assert c.faith(b) == 9
    d.check()


def test_skuld_valchiria_del_destino():
    d = Duel("Skuld, valchiria del destino", "h")
    p = d.p
    a = d.put("g", "Einherjar della lancia")
    d.play()
    assert p.deck[-1] == a
    d.check()


def test_hildr_valchiria_della_battaglia():
    d = Duel("Hildr, valchiria della battaglia", "")
    c = d.c
    p = d.p
    a = d.put("a", None)
    b = d.put("d", None)
    c.swap(a, b)
    assert len(p.hand) == 1
    d.check()


def test_sigrdrifa_maestra_delle_rune():
    d = Duel("Sigrdrífa, maestra delle rune", "d")
    p = d.p
    d.put("a", None)
    b = d.put("g", "Acqua")
    d.promote()
    assert b in p.hand
    d.check()


def test_freyja_signora_di_folkvangr():
    d = Duel("Freyja, signora di Fólkvangr", "")
    p = d.p
    a = d.put("g", None)
    d.emit("on_saint_defeated_in_battle", a)
    assert p.deck[0] == a and p.sin == 36
    d.check()


def test_corno_degli_einherjar():
    d = Duel("Corno degli Einherjar", "")
    c = d.c
    a = d.put("a", None)
    b = d.put("d", None)
    c.swap(a, b)
    assert c.force(b) == 8
    d.check()


def test_scudo_di_tiglio():
    d = Duel("Scudo di tiglio", "")
    c = d.c
    u = d.u
    a = d.put("a", None)
    b = d.put("A", None)
    d.hit(b, a)
    assert c.faith(a) == 8 and c.faith(u) == 4
    d.check()


def test_folkvangr():
    d = Duel("Fólkvangr", "")
    p = d.p
    a = d.put("g", "Huginn")
    d.put("g", "Muninn")
    d.put("g", "Loki")
    d.emit("on_turn_end")
    assert a in p.hand
    d.check()


def test_muro_di_scudi():
    d = Duel("Muro di scudi", "")
    c = d.c
    a = d.put("a", None)
    b = d.put("a", None)
    d.play()
    assert c.faith(a) == 15 and c.faith(b) == 15
    d.check()


def test_scelta_dei_caduti():
    d = Duel("Scelta dei caduti", "")
    p = d.p
    a = d.put("l", "Einherjar della lancia")
    d.play()
    assert a in p.hand
    d.check()


def test_asce_oltre_gli_scudi():
    d = Duel("Asce oltre gli scudi", "")
    c = d.c
    q = d.q
    a = d.put("a", None)
    b = d.put("d", None)
    t = d.put("R", None)
    c.swap(a, b)
    d.play()
    assert t in q.graveyard
    d.check()


def test_banchetto_di_shrimnir():
    d = Duel("Banchetto di Sæhrímnir", "")
    p = d.p
    d.put("b", "Valhalla")
    d.put("g", "Huginn")
    d.put("g", "Muninn")
    d.put("g", "Loki")
    d.play()
    assert p.sin == 35 and len(p.hand) == 2
    d.check()


def test_apprendista_di_svartalfheim():
    d = Duel("Apprendista di Svartalfheim", "")
    p = d.p
    a = d.put("h", "Acqua")
    d.activate()
    assert a in p.graveyard and len(p.hand) == 1
    d.check()


def test_brokkr():
    d = Duel("Brokkr", "h")
    p = d.p
    a = d.put("l", "Acqua")
    d.play()
    assert a in p.hand
    d.check()


def test_eitri():
    d = Duel("Eitri", "")
    p = d.p
    d.put("a", "Brokkr")
    b = d.put("g", "Acqua")
    d.put("h", "Cura")
    d.activate()
    assert b in p.hand
    d.check()


def test_custode_della_forgia():
    d = Duel("Custode della forgia", "")
    c = d.c
    u = d.u
    a = d.put("r", "Acqua")
    d.emit("on_card_played", a)
    assert c.faith(u) == c.base(u) + 2
    d.check()


def test_freyr_signore_di_gullinbursti():
    d = Duel("Freyr, signore di Gullinbursti", "")
    c = d.c
    u = d.u
    a = d.put("A", None)
    d.hit(u, a)
    assert c.faith(u) == c.base(u) - 5
    d.check()


def test_mantice_dei_nani():
    d = Duel("Mantice dei nani", "")
    c = d.c
    a = d.put("a", None)
    d.emit("on_turn_start")
    assert c.faith(a) == 16
    d.check()


def test_skiblanir():
    d = Duel("Skíðblaðnir", "")
    p = d.p
    u = d.u
    d.put("a", None)
    b = d.put("d", None)
    d.activate()
    assert u in p.hand and b in p.attack
    d.check()


def test_gullinbursti():
    d = Duel("Gullinbursti", "h")
    c = d.c
    a = d.put("a", "Freyr, signore di Gullinbursti")
    d.play()
    assert c.faith(a) == c.base(a) + 4 and c.force(a) == c.power(a) + 4
    d.check()


def test_draupnir():
    d = Duel("Draupnir", "")
    p = d.p
    a = d.put("g", "Acqua")
    d.emit("on_turn_start")
    d.emit("on_turn_start")
    d.activate()
    assert a in p.hand
    d.check()


def test_doni_per_gli_dei():
    d = Duel("Doni per gli dèi", "")
    p = d.p
    d.put("h", "Thor")
    b = d.put("l", "Acqua")
    d.play()
    assert b in p.hand
    d.check()


def test_morso_del_tafano():
    d = Duel("Morso del tafano", "")
    q = d.q
    d.put("a", "Loki")
    b = d.put("R", None)
    d.play()
    assert q.sin == 15 and b in q.graveyard
    d.check()


def test_metallo_rifuso():
    d = Duel("Metallo rifuso", "")
    p = d.p
    q = d.q
    a = d.put("r", None)
    b = d.put("R", None)
    d.play()
    assert a in p.graveyard and b in q.graveyard
    d.check()


def test_i_tre_doni_di_brokkr():
    d = Duel("I tre doni di Brokkr", "")
    c = d.c
    p = d.p
    a = d.put("g", "Mjolnir")
    d.put("r", "Draupnir")
    d.put("r", "Gullinbursti")
    v = d.put("a", None)
    d.play()
    assert a in p.hand and c.faith(v) == 16
    d.check()


def test_messaggero_di_hel():
    d = Duel("Messaggero di Hel", "")
    p = d.p
    d.emit("on_saint_defeated_in_battle")
    assert len(p.deck) == 9
    d.check()


def test_sentinella_di_gjoll():
    d = Duel("Sentinella di Gjöll", "")
    p = d.p
    e = d.e
    u = d.u
    a = d.put("g", None)
    assert dispatch(e, "protected", 1, False, card=a, source=u)
    assert a in p.graveyard
    d.check()


def test_hermor_cavaliere_di_sleipnir():
    d = Duel("Hermóðr, cavaliere di Sleipnir", "h")
    p = d.p
    a = d.put("g", "Baldr")
    d.put("h", "Cura")
    d.play()
    assert a in p.hand
    d.check()


def test_hor():
    d = Duel("Höðr", "h")
    c = d.c
    d.put("g", "Vischio")
    b = d.put("A", None)
    d.play()
    assert c.faith(b) == 9
    d.check()


def test_baldr():
    d = Duel("Baldr", "")
    c = d.c
    u = d.u
    a = d.put("A", None)
    d.hit(a, u)
    assert c.faith(u) == c.base(u)
    d.check()


def test_nanna():
    d = Duel("Nanna", "")
    c = d.c
    p = d.p
    u = d.u
    d.put("g", "Baldr")
    c.send(u)
    assert p.sin == 37
    d.check()


def test_hel_sovrana_dei_morti():
    d = Duel("Hel, sovrana dei morti", "")
    c = d.c
    a = d.put("g", "Huginn")
    b = d.put("G", "Muninn")
    t = d.put("A", None)
    d.activate()
    assert c.faith(t) == 12 - c.base(a) - c.base(b)
    d.check()


def test_viarr_il_silenzioso():
    d = Duel("Víðarr, il silenzioso", "h")
    p = d.p
    q = d.q
    d.put("g", "Odino")
    b = d.put("A", None)
    d.put("g", "Fenrir")
    d.play()
    assert b in q.graveyard and p.sin == 33
    d.check()


def test_heimdallr_guardiano_del_ponte():
    d = Duel("Heimdallr, guardiano del ponte", "d")
    q = d.q
    d.put("a", None)
    b = d.put("R", None)
    d.promote()
    assert b in q.graveyard
    d.check()


def test_briglia_di_sleipnir():
    d = Duel("Briglia di Sleipnir", "")
    c = d.c
    a = d.put("a", None)
    b = d.put("g", None)
    c.take(b)
    assert c.faith(a) == 14
    d.check()


def test_gjallarhorn():
    d = Duel("Gjallarhorn", "")
    p = d.p
    u = d.u
    d.put("a", "Heimdallr, guardiano del ponte")
    b = d.put("l", "Ragnarok")
    d.activate()
    assert b in p.hand and u in p.graveyard
    d.check()


def test_ponte_di_gjoll():
    d = Duel("Ponte di Gjöll", "")
    c = d.c
    p = d.p
    a = d.put("g", "Huginn")
    c.take(a)
    assert a in p.attack and p.inspiration == 48
    d.check()


def test_vischio():
    d = Duel("Vischio", "")
    c = d.c
    d.put("a", "Baldr")
    b = d.put("A", None)
    d.play()
    assert c.faith(b) == 8
    d.check()


def test_rogo_funebre_di_baldr():
    d = Duel("Rogo funebre di Baldr", "")
    p = d.p
    a = d.put("r", None)
    d.put("g", "Baldr")
    d.play()
    assert a in p.excommunicated and len(p.hand) == 2
    d.check()


def test_lacrime_negate():
    d = Duel("Lacrime negate", "")
    q = d.q
    a = d.put("A", "Huginn")
    d.play()
    assert a in q.excommunicated
    d.check()


def test_inverno_di_tre_anni():
    d = Duel("Inverno di tre anni", "")
    c = d.c
    a = d.put("a", None)
    d.put("g", None)
    d.put("g", None)
    d.put("g", None)
    d.put("G", None)
    d.put("G", None)
    d.put("G", None)
    d.play()
    assert c.faith(a) == 17
    d.check()


def test_dopo_il_ragnarok_requires_two_distinct_eligible_saints():
    d = Duel("Dopo il Ragnarok")
    d.put("g", "Ragnarok")
    d.put("g", "Huginn")
    d.put("g", "Huginn")
    d.put("g", "Adad, signore dei temporali")
    assert not runtime_cards.can_play(d.e, 0, d.u)[0]
    assert not d.e.play_card(0, 0, None).ok
    assert d.u in d.p.hand and not d.c.pool("s")
    d.put("g", "Muninn")
    assert runtime_cards.can_play(d.e, 0, d.u)[0]


def test_dopo_il_ragnarok():
    d = Duel("Dopo il Ragnarok", "")
    c = d.c
    p = d.p
    d.put("g", "Ragnarok")
    b = d.put("g", "Huginn")
    t = d.put("g", "Muninn")
    d.play()
    assert b in p.attack and t in p.attack and c.cards[t].exhausted
    d.check()


def test_ghiandaia_seminatrice():
    d = Duel("Ghiandaia seminatrice", "h")
    p = d.p
    a = d.put("g", "Albero di Pietra")
    d.play()
    assert p.deck[-1] == a
    d.check()


def test_micelio_del_sottobosco():
    d = Duel("Micelio del sottobosco", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("a", "Albero di Pietra")
    d.emit("on_card_destroyed_on_field", a)
    assert len(p.hand) == 1 and c.faith(u) == c.base(u) - 1
    d.check()


def test_picchio_della_corteccia():
    d = Duel("Picchio della corteccia", "")
    c = d.c
    q = d.q
    u = d.u
    d.hit()
    d.hit()
    assert q.sin == 10 + 2 * c.power(u)
    d.check()


def test_spirito_della_morena():
    d = Duel("Spirito della morena", "h")
    p = d.p
    a = d.put("g", "Pietra Bianca")
    b = d.put("g", "Pietra Nera")
    d.play()
    assert a in p.deck and b in p.deck
    d.check()


def test_anelli_di_crescita():
    d = Duel("Anelli di crescita", "")
    p = d.p
    d.put("a", "Albero di Pietra")
    d.emit("on_turn_start")
    d.emit("on_turn_start")
    d.activate()
    assert len(p.hand) == 1
    d.check()


def test_disseminazione():
    d = Duel("Disseminazione", "")
    p = d.p
    a = d.put("w", "Token Albero")
    d.play()
    assert a in p.attack
    d.check()


def test_disgelo():
    d = Duel("Disgelo", "")
    p = d.p
    d.put("g", "Inverno")
    b = d.put("g", "Pioggia")
    d.play()
    assert b in p.hand
    d.check()


def test_licheni_corrosivi():
    d = Duel("Licheni corrosivi", "")
    c = d.c
    a = d.put("A", None)
    d.play()
    assert c.faith(a) == 10
    d.check()


def test_colata_di_fango():
    d = Duel("Colata di fango", "")
    c = d.c
    a = d.put("A", None)
    b = d.put("g", "Pioggia")
    d.emit("on_card_played", b)
    d.play()
    assert c.faith(a) == 10 and c.force(a) == 4
    d.check()


def test_rinascita_dopo_il_fuoco():
    d = Duel("Rinascita dopo il fuoco", "")
    p = d.p
    a = d.put("g", "Incendio")
    b = d.put("g", "Albero di Pietra")
    d.play()
    assert b in p.hand and a in p.excommunicated
    d.check()


def test_scriba_della_casa_della_vita():
    d = Duel("Scriba della Casa della Vita", "h")
    p = d.p
    a = d.put("l", "Piaga delle Locuste")
    d.play()
    assert a in p.graveyard and len(p.hand) == 1
    d.check()


def test_custode_della_bilancia():
    d = Duel("Custode della bilancia", "")
    c = d.c
    p = d.p
    a = d.put("g", None)
    c.ban(a)
    assert p.sin == 38
    d.check()


def test_khepri_sole_nascente():
    d = Duel("Khepri, sole nascente", "d")
    c = d.c
    a = d.put("a", None)
    d.emit("on_turn_start")
    assert c.faith(a) == 14
    d.check()


def test_sekhmet_la_leonessa():
    d = Duel("Sekhmet, la Leonessa", "")
    q = d.q
    d.emit("on_this_card_kills_in_battle")
    assert q.sin == 13
    d.check()


def test_thot_scriba_del_giudizio():
    d = Duel("Thot, scriba del giudizio", "h")
    p = d.p
    a = d.put("l", None)
    d.play()
    assert a in p.hand and len(p.graveyard) == 1
    d.check()


def test_ma_at_peso_della_verita():
    d = Duel("Ma'at, peso della verità", "")
    p = d.p
    a = d.put("g", None)
    d.activate()
    assert a in p.excommunicated and p.sin == 28
    d.check()


def test_scarabeo_del_cuore():
    d = Duel("Scarabeo del cuore", "")
    p = d.p
    u = d.u
    a = d.put("a", None)
    d.emit("on_card_destroyed_on_field", a)
    assert p.sin == 36 and u in p.graveyard
    d.check()


def test_piuma_di_ma_at():
    d = Duel("Piuma di Ma'at", "")
    p = d.p
    q = d.q
    u = d.u
    d.put("h", None)
    b = d.put("A", None)
    d.activate()
    assert b in q.graveyard and u in p.graveyard
    d.check()


def test_fasciatura_di_lino():
    d = Duel("Fasciatura di lino", "")
    c = d.c
    p = d.p
    a = d.put("a", "Anubi")
    b = d.put("g", "Mummificazione")
    d.play()
    assert b in p.hand and c.faith(a) == c.base(a) + 3
    d.check()


def test_sabbia_negli_ingranaggi():
    d = Duel("Sabbia negli ingranaggi", "")
    q = d.q
    d.put("r", "Piramide: Cheope")
    b = d.put("A", None)
    d.play()
    assert b in q.graveyard
    d.check()


def test_inno_al_disco_solare():
    d = Duel("Inno al disco solare", "")
    c = d.c
    p = d.p
    a = d.put("a", "Khepri, sole nascente")
    d.play()
    assert c.faith(a) == c.base(a) + 6 and len(p.hand) == 1
    d.check()


def test_ammit_divoratrice_dei_cuori():
    d = Duel("Ammit, divoratrice dei cuori", "")
    q = d.q
    a = d.put("G", None)
    b = d.put("R", None)
    d.play()
    assert a in q.excommunicated and b in q.graveyard
    d.check()


def test_apertura_della_bocca():
    d = Duel("Apertura della bocca", "")
    p = d.p
    d.put("g", "Rito Funebre")
    b = d.put("g", "Osiride")
    d.play()
    assert b in p.hand and p.sin == 36 and (len(p.hand) == 2)
    d.check()


def test_larva_gub_ner():
    d = Duel("Larva Gub-ner", "")
    p = d.p
    a = d.put("w", "Token Gub-ner")
    d.emit("on_saint_defeated_in_battle")
    assert a in p.attack
    d.check()


def test_gub_ner_cavo():
    d = Duel("Gub-ner Cavo", "")
    c = d.c
    u = d.u
    d.put("a", "Token Gub-ner")
    assert c.force(u) == c.power(u) + 2
    d.check()


def test_incisore_di_ya_ner():
    d = Duel("Incisore di Ya-ner", "h")
    p = d.p
    a = d.put("l", "Gub-ner Cavo")
    d.play()
    assert a in p.hand
    d.check()


def test_gub_ner_bifronte():
    d = Duel("Gub-ner Bifronte", "")
    c = d.c
    a = d.put("a", "Token Gub-ner")
    b = d.put("A", None)
    d.emit("on_card_destroyed_on_field", a)
    assert c.faith(b) == 10
    d.check()


def test_levatrice_del_vuoto():
    d = Duel("Levatrice del Vuoto", "")
    c = d.c
    d.put("h", None)
    d.put("w", "Token Gub-ner")
    d.emit("on_turn_end")
    assert c.has("Token Gub-ner")
    d.check()


def test_gub_ner_di_prima_stirpe():
    d = Duel("Gub-ner di Prima Stirpe", "")
    q = d.q
    d.put("a", "Token Gub-ner")
    b = d.put("R", None)
    d.activate()
    assert b in q.graveyard
    d.check()


def test_uovo_di_ya_ner():
    d = Duel("Uovo di Ya-ner", "")
    p = d.p
    u = d.u
    a = d.put("w", "Token Gub-ner")
    d.emit("on_turn_start")
    assert u in p.graveyard and a in p.attack
    d.check()


def test_mandibola_gub_ner():
    d = Duel("Mandibola Gub-ner", "")
    q = d.q
    a = d.put("a", "Token Gub-ner")
    d.emit("on_card_destroyed_on_field", a)
    assert q.sin == 12
    d.check()


def test_richiamo_di_ya_ner():
    d = Duel("Richiamo di Ya-ner", "")
    c = d.c
    p = d.p
    a = d.put("a", "Ya-ner")
    b = d.put("w", "Token Gub-ner")
    d.play()
    assert b in p.attack and c.faith(a) == c.base(a) + 2
    d.check()


def test_covata_incompleta():
    d = Duel("Covata incompleta", "")
    p = d.p
    a = d.put("l", "Huginn")
    b = d.put("w", "Token Gub-ner")
    d.play()
    assert a in p.excommunicated and b in p.attack
    d.check()


def test_fame_della_covata():
    d = Duel("Fame della covata", "")
    c = d.c
    d.put("a", "Token Gub-ner")
    d.put("a", "Token Gub-ner")
    t = d.put("A", None)
    d.play()
    assert c.faith(t) == 6
    d.check()


def test_ultima_pagina_di_ya_ner():
    d = Duel("Ultima pagina di Ya-ner", "")
    c = d.c
    p = d.p
    u = d.u
    d.put("g", "Libro di Ya-ner")
    d.put("w", "Token Gub-ner")
    d.put("w", "Token Gub-ner")
    d.play()
    assert c.count("s", "T") == 2 and u in p.excommunicated
    d.check()


def test_scheggia_vivente_di_ykkndar():
    d = Duel("Scheggia vivente di Ykknødar", "l")
    c = d.c
    a = d.put("A", None)
    c.ban_top()
    assert c.faith(a) == 10
    d.check()


def test_lettore_del_rovescio():
    d = Duel("Lettore del rovescio", "h")
    p = d.p
    a = p.deck[0]
    d.play()
    assert p.deck[-1] == a
    d.check()


def test_occhio_di_ph():
    d = Duel("Occhio di Ph", "")
    p = d.p
    a = p.deck[0]
    d.activate()
    assert p.deck[-1] == a
    d.check()


def test_custode_della_frattura():
    d = Duel("Custode della frattura", "")
    c = d.c
    p = d.p
    a = d.put("l", "Acqua")
    c.ban_top()
    assert a in p.artifacts and p.sin == 43
    d.check()


def test_riflesso_di_llakhnal():
    d = Duel("Riflesso di Llakhnal", "")
    p = d.p
    u = d.u
    d.emit("on_turn_end")
    assert u in p.excommunicated
    d.check()


def test_dissolutore_di_av():
    d = Duel("Dissolutore di Av", "h")
    p = d.p
    q = d.q
    a = d.put("x", "Acqua")
    d.put("x", "Huginn")
    t = d.put("R", None)
    d.play()
    assert a in p.deck and t in q.graveyard
    d.check()


def test_araldo_di_ykkndar():
    d = Duel("Araldo di Ykknødar", "h")
    p = d.p
    q = d.q
    a = d.put("l", "Specchio di Ykknødar")
    p.sin = q.sin = 41
    d.play()
    assert a in p.hand
    d.check()


def test_ph_ljep_bocca_del_nulla():
    d = Duel("Ph'ljep, bocca del nulla", "")
    p = d.p
    q = d.q
    a = d.put("r", None)
    b = d.put("A", None)
    d.activate()
    assert a in p.excommunicated and b in q.excommunicated
    d.check()


def test_lente_incrinata():
    d = Duel("Lente incrinata", "")
    c = d.c
    q = d.q
    c.ban_top()
    assert q.sin == 14
    d.check()


def test_dorso_dello_specchio():
    d = Duel("Dorso dello Specchio", "")
    c = d.c
    p = d.p
    a = p.deck[0]
    c.ban_top()
    assert a in p.excommunicated
    d.check()


def test_sacrificio_memoria():
    d = Duel("Sacrificio: Memoria", "")
    p = d.p
    d.put("h", "Cura")
    b = d.put("g", "Cura")
    t = d.put("x", "Acqua")
    d.activate()
    assert t in p.hand and b in p.excommunicated
    d.check()


def test_archivio_dei_nomi_perduti():
    d = Duel("Archivio dei nomi perduti", "")
    e = d.e
    d.put("x", "Huginn")
    b = d.put("h", "Huginn")
    assert dispatch(e, "cost", 0, 3, card=b) == 1
    d.check()


def test_sillaba_mancante():
    d = Duel("Sillaba mancante", "")
    c = d.c
    p = d.p
    a = d.put("x", None)
    b = d.put("a", None)
    d.play()
    assert p.deck[0] == a and c.faith(b) == 14
    d.check()


def test_taglio_del_riflesso():
    d = Duel("Taglio del riflesso", "")
    p = d.p
    d.put("x", None)
    d.play()
    assert p.sin == 38
    d.check()


def test_margine_del_libro():
    d = Duel("Margine del Libro", "")
    p = d.p
    a = p.deck[-1]
    d.play()
    assert p.deck[0] == a
    d.check()


def test_febbre_di_kah():
    d = Duel("Febbre di Kah", "")
    q = d.q
    a = d.put("A", None)
    d.play()
    assert a in q.graveyard
    d.check()


def test_patto_di_av():
    d = Duel("Patto di Av", "")
    p = d.p
    a = d.put("g", "Acqua")
    d.play()
    assert a in p.hand and p.sin == 43
    d.check()


def test_doppio_negativo():
    d = Duel("Doppio negativo", "")
    p = d.p
    q = d.q
    a = d.put("x", None)
    b = d.put("A", None)
    d.play()
    assert b in q.hand and p.deck[0] == a
    d.check()


def test_nome_cancellato():
    d = Duel("Nome cancellato", "")
    c = d.c
    p = d.p
    a = d.put("x", None)
    b = d.put("A", None)
    d.play()
    assert c.faith(b) == 6 and a in p.deck
    d.check()


def test_paradosso_di_av():
    d = Duel("Paradosso di Av", "")
    p = d.p
    q = d.q
    d.put("x", None)
    d.put("x", None)
    d.put("x", None)
    d.put("x", None)
    d.put("x", None)
    p.sin = 55
    d.play()
    assert p.sin == 59 and q.sin == 14 and (len(p.hand) == 2)
    d.check()


def test_faglia_di_ph():
    d = Duel("Faglia di Ph", "")
    q = d.q
    d.put("b", None)
    b = d.put("R", None)
    d.play()
    assert q.sin == 12 and b in q.excommunicated
    d.check()


def test_il_mondo_dietro_il_vetro():
    d = Duel("Il mondo dietro il vetro", "")
    p = d.p
    q = d.q
    u = d.u
    a = d.put("a", None)
    b = d.put("A", None)
    d.play()
    assert a in p.excommunicated and u in p.excommunicated and (b in q.excommunicated)
    d.check()


def test_ragazzo_del_campo_di_gioco():
    d = Duel("Ragazzo del campo di gioco", "")
    p = d.p
    a = d.put("g", "Palla di caucciù")
    d.emit("on_saint_defeated_in_battle")
    assert p.deck[-1] == a
    d.check()


def test_intagliatore_di_zucche():
    d = Duel("Intagliatore di zucche", "h")
    p = d.p
    a = d.put("h", None)
    b = d.put("g", "Testa di zucca")
    d.play()
    assert b in p.hand and a in p.graveyard
    d.check()


def test_giocatore_del_sole():
    d = Duel("Giocatore del sole", "")
    c = d.c
    u = d.u
    a = d.put("h", "Palla di caucciù")
    d.play(a)
    assert c.faith(u) == c.base(u) + 4
    d.check()


def test_giocatrice_della_luna():
    d = Duel("Giocatrice della luna", "")
    c = d.c
    u = d.u
    a = d.put("h", "Palla di caucciù")
    b = d.put("a", None)
    d.play(a)
    c.take(a)
    c.as_source(a).attach(b, 2, 2)
    assert c.force(u) == c.power(u) + 4
    d.check()


def test_arbitro_dei_signori():
    d = Duel("Arbitro dei Signori", "")
    c = d.c
    a = d.put("h", "Palla di caucciù")
    b = d.put("a", None)
    t = d.put("R", None)
    d.play(a)
    c.take(a)
    c.as_source(a).attach(b, 2, 2)
    assert c.faith(t) == 10
    d.check()


def test_hunahpu():
    d = Duel("Hunahpu", "h")
    p = d.p
    a = d.put("l", "Ixbalanque")
    d.play()
    assert a in p.hand
    d.check()


def test_ixbalanque():
    d = Duel("Ixbalanque", "h")
    p = d.p
    a = d.put("g", "Hunahpu")
    d.play()
    assert a in p.hand
    d.check()


def test_hun_hunahpu():
    d = Duel("Hun Hunahpu", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("l", "Hunahpu")
    c.send(u)
    assert a in p.hand
    d.check()


def test_palla_di_caucciu():
    d = Duel("Palla di caucciù", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("a", None)
    d.play()
    d.activate()
    assert c.force(a) == 8 and u in p.hand
    d.check()


def test_testa_di_zucca():
    d = Duel("Testa di zucca", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("a", None)
    b = d.put("A", None)
    c.cards[a].current_faith = 1
    d.hit(b, a)
    assert c.faith(a) == 1 and u in p.graveyard
    d.check()


def test_campo_del_gioco_della_palla():
    d = Duel("Campo del gioco della palla", "")
    p = d.p
    d.put("a", None)
    b = d.put("h", "Palla di caucciù")
    d.play(b)
    assert p.sin == 38
    d.check()


def test_passaggio_di_fianco():
    d = Duel("Passaggio di fianco", "")
    c = d.c
    d.put("a", None)
    b = d.put("a", None)
    v = d.put("h", "Palla di caucciù")
    d.play(v)
    d.play()
    assert c.host(v) == b and c.faith(b) == 16
    d.check()


def test_richiamo_dei_gemelli():
    d = Duel("Richiamo dei gemelli", "")
    p = d.p
    d.put("h", "Hunahpu")
    b = d.put("l", "Ixbalanque")
    d.play()
    assert b in p.hand
    d.check()


def test_rimbalzo_contro_il_muro():
    d = Duel("Rimbalzo contro il muro", "")
    c = d.c
    a = d.put("a", None)
    b = d.put("A", None)
    t = d.put("h", "Palla di caucciù")
    d.play(t)
    d.hit(b, a)
    assert c.faith(b) == 9
    d.check()


def test_tiro_nellanello():
    d = Duel("Tiro nell’anello", "")
    c = d.c
    q = d.q
    d.put("a", "Hunahpu")
    b = d.put("a", "Ixbalanque")
    t = d.put("h", "Palla di caucciù")
    v = d.put("R", None)
    d.play(t)
    c.take(t)
    c.as_source(t).attach(b, 2, 2)
    d.play()
    assert v in q.graveyard
    d.check()


def test_vittoria_sui_signori():
    d = Duel("Vittoria sui Signori", "")
    p = d.p
    q = d.q
    d.put("a", "Hunahpu")
    d.put("a", "Ixbalanque")
    t = d.put("h", "Palla di caucciù")
    v = d.put("A", None)
    d.play(t)
    d.play()
    assert v in q.hand and p.sin == 34
    d.check()


def test_guida_del_crocevia():
    d = Duel("Guida del crocevia", "h")
    p = d.p
    a = d.put("l", "Casa dell’oscurità")
    d.play()
    assert a in p.graveyard
    d.check()


def test_portatore_di_torce():
    d = Duel("Portatore di torce", "")
    c = d.c
    u = d.u
    a = d.put("h", "Casa dei giaguari")
    d.put("A", None)
    d.play(a)
    assert c.faith(u) == c.base(u) + 2
    d.check()


def test_giaguaro_delle_prove():
    d = Duel("Giaguaro delle prove", "h")
    c = d.c
    d.put("g", "Casa dei giaguari")
    b = d.put("A", None)
    d.play()
    assert c.faith(b) == 10
    d.check()


def test_messaggero_di_camazotz():
    d = Duel("Messaggero di Camazotz", "")
    p = d.p
    a = d.put("g", "Casa dei pipistrelli")
    d.emit("on_saint_defeated_in_battle")
    assert a in p.hand
    d.check()


def test_custode_delle_lame():
    d = Duel("Custode delle lame", "")
    p = d.p
    q = d.q
    a = d.put("g", "Casa dei giaguari")
    b = d.put("R", None)
    d.activate()
    assert a in p.excommunicated and b in q.graveyard
    d.check()


def test_signore_delle_sei_prove():
    d = Duel("Signore delle sei prove", "h")
    p = d.p
    d.put("g", "Casa dei giaguari")
    d.put("g", "Casa del freddo")
    d.play()
    assert p.sin == 36
    d.check()


def test_torcia_di_ocote():
    d = Duel("Torcia di ocote", "")
    p = d.p
    a = d.put("h", "Casa dei giaguari")
    b = d.put("l", "Casa delle lame")
    d.put("A", None)
    d.play(a)
    assert b in p.hand
    d.check()


def test_casa_delloscurita():
    d = Duel("Casa dell’oscurità", "")
    c = d.c
    a = d.put("A", None)
    d.play()
    assert c.disabled(a)
    d.check()


def test_casa_del_freddo():
    d = Duel("Casa del freddo", "")
    c = d.c
    a = d.put("A", None)
    d.put("g", "Casa dell’oscurità")
    d.play()
    assert c.faith(a) == 10 and c.force(a) == 4
    d.check()


def test_casa_dei_giaguari():
    d = Duel("Casa dei giaguari", "")
    c = d.c
    a = d.put("A", None)
    d.play()
    assert c.faith(a) == 8
    d.check()


def test_casa_delle_lame():
    d = Duel("Casa delle lame", "")
    c = d.c
    a = d.put("A", None)
    d.put("g", "Casa dei giaguari")
    d.play()
    assert c.force(a) == 1
    d.check()


def test_casa_del_fuoco():
    d = Duel("Casa del fuoco", "")
    c = d.c
    a = d.put("a", None)
    b = d.put("A", None)
    d.put("g", "Casa del freddo")
    d.play()
    assert c.faith(a) == 11 and c.faith(b) == 9
    d.check()


def test_casa_dei_pipistrelli():
    d = Duel("Casa dei pipistrelli", "")
    c = d.c
    a = d.put("a", None)
    b = d.put("A", None)
    d.hit(b, a)
    assert c.force(b) == 2
    d.check()


def test_prova_superata():
    d = Duel("Prova superata", "")
    c = d.c
    p = d.p
    d.put("g", "Casa dell’oscurità")
    d.put("g", "Casa del freddo")
    d.play()
    assert c.count("x") == 2 and len(p.hand) == 2
    d.check()


def test_sentenza_di_xibalba():
    d = Duel("Sentenza di Xibalba", "")
    q = d.q
    d.put("g", "Casa dell’oscurità")
    d.put("g", "Casa del freddo")
    d.put("g", "Casa dei giaguari")
    d.put("g", "Casa delle lame")
    y = d.put("A", None)
    z = d.put("R", None)
    d.play()
    assert y in q.graveyard and z in q.graveyard
    d.check()


def test_seminatore_della_milpa():
    d = Duel("Seminatore della milpa", "")
    c = d.c
    p = d.p
    u = d.u
    c.send(u)
    assert len(p.hand) == 1
    d.check()


def test_chicco_di_mais_rosso():
    d = Duel("Chicco di mais rosso", "g")
    c = d.c
    u = d.u
    a = d.put("a", None)
    c.summon(u)
    assert c.faith(a) == 15
    d.check()


def test_chicco_di_mais_bianco():
    d = Duel("Chicco di mais bianco", "")
    c = d.c
    p = d.p
    u = d.u
    c.send(u)
    assert p.sin == 38
    d.check()


def test_chicco_di_mais_giallo():
    d = Duel("Chicco di mais giallo", "g")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("g", "Chicco di mais bianco")
    c.summon(u)
    assert a in p.attack
    d.check()


def test_chicco_di_mais_nero():
    d = Duel("Chicco di mais nero", "")
    c = d.c
    u = d.u
    d.put("a", "Chicco di mais bianco")
    b = d.put("A", None)
    c.send(u)
    assert c.faith(b) == 10
    d.check()


def test_tessitrice_di_ix_chel():
    d = Duel("Tessitrice di Ix Chel", "")
    p = d.p
    a = d.put("h", "Chicco di mais bianco")
    d.activate()
    assert p.sin == 37 and a in p.deck
    d.check()


def test_ixquic_madre_dei_gemelli():
    d = Duel("Ixquic, madre dei gemelli", "h")
    p = d.p
    a = d.put("l", "Chicco di mais rosso")
    d.play()
    assert a in p.hand
    d.check()


def test_chaac_portatore_di_pioggia():
    d = Duel("Chaac, portatore di pioggia", "h")
    c = d.c
    p = d.p
    q = d.q
    d.put("a", None)
    d.put("g", "Chicco di mais rosso")
    b = d.put("R", None)
    d.play()
    assert b in q.graveyard and c.faith(p.attack[0]) == 15
    d.check()


def test_cesta_del_raccolto():
    d = Duel("Cesta del raccolto", "")
    c = d.c
    p = d.p
    a = d.put("g", "Chicco di mais rosso")
    b = d.put("g", "Chicco di mais bianco")
    t = d.put("g", "Semina nella cenere")
    c.summon(a)
    d.emit("on_turn_end")
    c.summon(b)
    d.activate()
    assert t in p.hand
    d.check()


def test_milpa_sacra():
    d = Duel("Milpa sacra", "")
    c = d.c
    p = d.p
    e = d.e
    a = d.put("h", "Chicco di mais bianco")
    assert dispatch(e, "cost", 0, 4, card=a) == 2
    d.play(a)
    c.send(a)
    assert p.sin == 36
    d.check()


def test_semina_nella_cenere():
    d = Duel("Semina nella cenere", "")
    p = d.p
    d.put("h", "Chicco di mais rosso")
    d.play()
    assert len(p.hand) == 1
    d.check()


def test_germoglio_dal_cenote():
    d = Duel("Germoglio dal cenote", "")
    p = d.p
    d.put("r", "Cenote Sacro")
    b = d.put("g", "Chicco di mais bianco")
    d.play()
    assert b in p.attack
    d.check()


def test_radici_tra_le_pietre():
    d = Duel("Radici tra le pietre", "")
    q = d.q
    d.put("h", "Chicco di mais rosso")
    d.put("h", "Chicco di mais bianco")
    t = d.put("B", None)
    d.play()
    assert t in q.hand
    d.check()


def test_quattro_colori_del_mais():
    d = Duel("Quattro colori del mais", "")
    p = d.p
    d.put("g", "Chicco di mais rosso")
    d.put("g", "Chicco di mais bianco")
    d.put("g", "Chicco di mais giallo")
    d.put("g", "Chicco di mais nero")
    d.play()
    assert p.sin == 34 and len(p.hand) == 2
    d.check()


def test_dio_del_mais_rinato():
    d = Duel("Dio del mais rinato", "h")
    c = d.c
    p = d.p
    u = d.u
    d.put("g", "Chicco di mais rosso")
    d.put("g", "Chicco di mais bianco")
    d.put("g", "Chicco di mais giallo")
    d.put("g", "Chicco di mais nero")
    d.play()
    assert u in p.attack and c.count("x") == 4 and (p.inspiration == 50)
    d.check()


def test_staffetta():
    d = Duel("Staffetta", "d")
    p = d.p
    d.put("a", None)
    b = d.put("h", None)
    d.promote()
    assert len(p.hand) == 2 and b in p.graveyard
    d.check()


def test_picchiere_di_leva():
    d = Duel("Picchiere di leva", "")
    c = d.c
    u = d.u
    a = d.put("A", None)
    d.hit(a, u)
    assert c.faith(a) == 8
    d.check()


def test_barelliere():
    d = Duel("Barelliere", "d")
    c = d.c
    a = d.put("a", None)
    b = d.put("A", None)
    d.hit(b, a)
    assert c.faith(a) == 9
    d.check()


def test_fromboliere():
    d = Duel("Fromboliere", "h")
    c = d.c
    a = d.put("D", None)
    d.play()
    assert c.faith(a) == 9
    d.check()


def test_archivista_itinerante():
    d = Duel("Archivista itinerante", "h")
    p = d.p
    d.put("g", None)
    d.put("g", "Acqua")
    d.put("g", "Cura")
    d.play()
    assert len(p.hand) == 2 and (not p.graveyard)
    d.check()


def test_guardiano_del_ponte():
    d = Duel("Guardiano del ponte", "")
    c = d.c
    u = d.u
    a = d.put("A", None)
    d.hit(a, u)
    assert c.faith(u) == 1
    d.check()


def test_esploratrice():
    d = Duel("Esploratrice", "h")
    p = d.p
    a = d.put("l", None)
    d.play()
    assert a in p.hand
    d.check()


def test_fabbro_ambulante():
    d = Duel("Fabbro ambulante", "h")
    c = d.c
    a = d.put("r", None)
    d.play()
    assert c.faith(a) == 16
    d.check()


def test_disertore():
    d = Duel("Disertore", "")
    p = d.p
    u = d.u
    d.emit("on_this_card_kills_in_battle")
    d.emit("on_turn_end")
    assert u in p.hand
    d.check()


def test_geniera():
    d = Duel("Geniera", "d")
    q = d.q
    d.put("a", None)
    b = d.put("R", None)
    d.promote()
    assert b in q.graveyard
    d.check()


def test_cerusico():
    d = Duel("Cerusico", "")
    c = d.c
    u = d.u
    a = d.put("a", None)
    d.activate()
    assert c.faith(a) == 17 and c.faith(u) == 4
    d.check()


def test_sentinella_veterana():
    d = Duel("Sentinella veterana", "d")
    c = d.c
    p = d.p
    d.put("a", None)
    b = d.put("A", None)
    d.promote()
    assert c.force(b) == 3 and p.sin == 35
    d.check()


def test_duellante():
    d = Duel("Duellante", "")
    c = d.c
    q = d.q
    u = d.u
    a = d.put("A", None)
    d.hit(u, a)
    assert a in q.graveyard and c.force(u) == 6
    d.check()


def test_portastendardo():
    d = Duel("Portastendardo", "d")
    c = d.c
    a = d.put("a", None)
    assert c.force(a) == 10
    d.check()


def test_capitano_della_retroguardia():
    d = Duel("Capitano della retroguardia", "")
    c = d.c
    p = d.p
    a = d.put("a", None)
    b = d.put("d", None)
    c.swap(a, b)
    assert c.faith(b) == 15 and len(p.hand) == 1
    d.check()


def test_mercante_di_reliquie():
    d = Duel("Mercante di reliquie", "h")
    p = d.p
    a = d.put("h", "Acqua")
    b = d.put("g", "Aria")
    d.play()
    assert b in p.artifacts and a in p.graveyard
    d.check()


def test_giudice_errante():
    d = Duel("Giudice errante", "h")
    p = d.p
    d.play()
    assert p.sin == 25
    d.check()


def test_maestra_dassedio():
    d = Duel("Maestra d’assedio", "")
    c = d.c
    u = d.u
    a = d.put("R", None)
    b = d.put("A", None)
    d.hit(u, b)
    assert c.faith(a) == 12 - c.power(u)
    d.check()


def test_cartografo_cieco():
    d = Duel("Cartografo cieco", "h")
    p = d.p
    d.put("l", None)
    d.put("l", "Acqua")
    d.play()
    assert len(p.hand) == 3 and len(p.graveyard) == 2
    d.check()


def test_ultimo_difensore():
    d = Duel("Ultimo difensore", "")
    p = d.p
    e = d.e
    u = d.u
    a = d.put("g", None)
    assert dispatch(e, "prevent", 0, False, card=u, cause="effect")
    assert a in p.excommunicated
    d.check()


def test_bisaccia():
    d = Duel("Bisaccia", "h")
    c = d.c
    p = d.p
    u = d.u
    d.put("h", "Cura")
    d.play()
    c.send(u)
    assert len(p.hand) == 2
    d.check()


def test_stecca_di_legno():
    d = Duel("Stecca di legno", "")
    c = d.c
    e = d.e
    a = d.put("a", None)
    assert dispatch(e, "prevent", 0, False, card=a, cause="battle")
    assert c.faith(a) == 5
    d.check()


def test_registro_dei_caduti():
    d = Duel("Registro dei caduti", "")
    c = d.c
    p = d.p
    a = d.put("a", "Huginn")
    b = d.put("a", "Muninn")
    c.send(a)
    c.send(b)
    d.activate()
    assert a in p.attack
    d.check()


def test_corda_da_scalata():
    d = Duel("Corda da scalata", "")
    c = d.c
    p = d.p
    d.put("a", None)
    b = d.put("d", None)
    d.activate()
    assert b in p.attack and c.force(b) == 9
    d.check()


def test_clessidra_incrinata():
    d = Duel("Clessidra incrinata", "")
    c = d.c
    p = d.p
    u = d.u
    d.emit("on_turn_start")
    assert len(p.hand) == 1 and c.faith(u) == 4
    d.check()


def test_ariete_da_campo():
    d = Duel("Ariete da campo", "")
    q = d.q
    d.put("h", None)
    b = d.put("B", None)
    d.activate()
    assert q.sin == 22 and b in q.graveyard
    d.check()


def test_infermeria_da_campo():
    d = Duel("Infermeria da campo", "")
    c = d.c
    a = d.put("d", None)
    d.emit("on_turn_end")
    assert c.faith(a) == 15
    d.check()


def test_torre_di_vedetta():
    d = Duel("Torre di vedetta", "")
    p = d.p
    a = p.deck[-1]
    d.emit("on_turn_start")
    assert a in p.deck[:2]
    d.check()


def test_mercato_coperto():
    d = Duel("Mercato coperto", "")
    p = d.p
    a = d.put("h", "Acqua")
    b = d.put("l", "Aria")
    d.activate()
    assert b in p.hand and a in p.deck
    d.check()


def test_ossario_comune():
    d = Duel("Ossario comune", "")
    p = d.p
    a = d.put("g", None)
    b = d.put("g", "Huginn")
    d.emit("on_saint_defeated_in_battle", a)
    assert b in p.attack
    d.check()


def test_cambio_della_guardia():
    d = Duel("Cambio della guardia", "")
    p = d.p
    a = d.put("a", None)
    b = d.put("h", "Huginn")
    d.play()
    assert a in p.hand and b in p.attack
    d.check()


def test_bende_di_fortuna():
    d = Duel("Bende di fortuna", "")
    c = d.c
    a = d.put("a", None)
    c.cards[a].current_faith = 2
    d.play()
    assert c.faith(a) == 9
    d.check()


def test_inventario():
    d = Duel("Inventario", "")
    p = d.p
    d.put("l", "Acqua")
    d.put("l", "Aria")
    d.play()
    assert len(p.hand) == 2
    d.check()


def test_ripiegamento():
    d = Duel("Ripiegamento", "")
    p = d.p
    e = d.e
    a = d.put("a", None)
    b = d.put("H", "Mela del Peccato")
    respond(e, "target", 0, a, source=b, curse=True)
    assert a in p.hand
    d.check()


def test_razione_doppia():
    d = Duel("Razione doppia", "")
    c = d.c
    a = d.put("a", None)
    b = d.put("d", None)
    d.put("h", None)
    d.play()
    assert c.faith(a) == 17 and c.force(b) == 8
    d.check()


def test_debito_saldato():
    d = Duel("Debito saldato", "")
    p = d.p
    u = d.u
    d.put("g", None)
    d.put("g", "Acqua")
    d.put("g", "Cura")
    d.play()
    assert p.sin == 33 and u in p.excommunicated
    d.check()


def test_lettera_dal_fronte():
    d = Duel("Lettera dal fronte", "")
    c = d.c
    p = d.p
    a = d.put("a", None)
    c.send(a)
    d.play()
    assert len(p.hand) == 2
    d.check()


def test_recupero_tra_le_macerie():
    d = Duel("Recupero tra le macerie", "")
    p = d.p
    a = d.put("g", "Chiesa")
    d.play()
    assert p.building == a
    d.check()


def test_tregua_armata():
    d = Duel("Tregua armata", "")
    p = d.p
    u = d.u
    a = d.put("A", None)
    d.hit(a)
    assert p.sin == 40 and u in p.excommunicated
    d.check()


def test_ultime_riserve():
    d = Duel("Ultime riserve", "")
    c = d.c
    d.put("A", None)
    d.put("A", None)
    d.put("h", "Huginn")
    d.put("h", "Muninn")
    d.play()
    assert c.count("s") == 2
    d.check()


def test_sasso_vagante():
    d = Duel("Sasso vagante", "")
    c = d.c
    a = d.put("A", None)
    d.play()
    assert c.faith(a) == 10
    d.check()


def test_punta_spezzata():
    d = Duel("Punta spezzata", "")
    c = d.c
    a = d.put("A", None)
    d.play()
    assert c.force(a) == 3
    d.check()


def test_fuoco_incrociato():
    d = Duel("Fuoco incrociato", "")
    c = d.c
    a = d.put("A", None)
    b = d.put("D", None)
    d.play()
    assert c.faith(a) == 9 and c.faith(b) == 9
    d.check()


def test_ruggine():
    d = Duel("Ruggine", "")
    q = d.q
    a = d.put("R", "Acqua")
    d.put("R", None)
    d.play()
    assert a in q.graveyard
    d.check()


def test_conto_in_sospeso():
    d = Duel("Conto in sospeso", "")
    p = d.p
    q = d.q
    e = d.e
    a = d.put("a", None)
    respond(e, "destroy", 0, a)
    assert p.sin == 28 and q.sin == 22
    d.check()


def test_taglio_dei_rifornimenti():
    d = Duel("Taglio dei rifornimenti", "")
    q = d.q
    a = d.put("D", None)
    d.play()
    assert a in q.graveyard
    d.check()


def test_ordine_di_sgombero():
    d = Duel("Ordine di sgombero", "")
    p = d.p
    a = d.put("b", None)
    d.play()
    assert a in p.hand and p.temporary_inspiration == 4
    d.check()


def test_scambio_di_prigionieri():
    d = Duel("Scambio di prigionieri", "")
    p = d.p
    q = d.q
    d.put("a", "Huginn")
    b = d.put("A", None)
    d.play()
    assert len(p.hand) == 3 and b in q.hand
    d.check()


def test_demolizione_controllata():
    d = Duel("Demolizione controllata", "")
    p = d.p
    q = d.q
    u = d.u
    d.put("r", None)
    b = d.put("R", None)
    t = d.put("R", None)
    d.play()
    assert b in q.graveyard and t in q.graveyard and (u in p.excommunicated)
    d.check()


def test_seminatrice_di_eleusi():
    d = Duel("Seminatrice di Eleusi", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("l", "Seme di melagrana")
    c.send(u)
    assert a in p.graveyard and len(p.hand) == 1
    d.check()


def test_aratore_di_eleusi():
    d = Duel("Aratore di Eleusi", "")
    c = d.c
    u = d.u
    a = d.put("r", "Seme di melagrana")
    c.send(a)
    assert c.faith(u) == c.base(u) + 3
    d.check()


def test_sacerdotessa_di_eleusi():
    d = Duel("Sacerdotessa di Eleusi", "h")
    p = d.p
    a = d.put("l", "Seme di melagrana")
    d.play()
    assert a in p.hand
    d.check()


def test_portatore_delle_fiaccole():
    d = Duel("Portatore delle fiaccole", "h")
    p = d.p
    a = d.put("l", "Fiaccole di Ecate")
    d.play()
    assert a in p.hand
    d.check()


def test_trittolemo():
    d = Duel("Trittolemo", "")
    p = d.p
    a = d.put("h", "Seme di melagrana")
    d.activate()
    assert len(p.hand) == 3 and a in p.graveyard
    d.check()


def test_ecate_dei_crocevia():
    d = Duel("Ecate dei crocevia", "h")
    c = d.c
    p = d.p
    a = d.put("l", "Persefone")
    d.put("r", "Fiaccole di Ecate")
    t = d.put("A", None)
    d.play()
    assert a in p.attack and c.faith(t) == 3
    d.check()


def test_hermes_psicopompo():
    d = Duel("Hermes Psicopompo", "")
    p = d.p
    a = d.put("g", "Persefone")
    d.activate()
    assert a in p.attack
    d.check()


def test_persefone():
    d = Duel("Persefone", "h")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("A", None)
    b = d.put("g", "Seme di melagrana")
    d.play()
    c.send(u)
    assert c.faith(a) == 7 and b in p.artifacts
    d.check()


def test_demetra():
    d = Duel("Demetra", "")
    c = d.c
    p = d.p
    d.put("r", "Seme di melagrana")
    b = d.put("g", "Persefone")
    d.activate()
    assert b in p.attack and c.force(b) == c.power(b) + 5
    d.check()


def test_ade():
    d = Duel("Ade", "")
    q = d.q
    d.put("a", "Persefone")
    b = d.put("A", None)
    t = d.put("R", None)
    d.activate()
    assert b in q.graveyard and t in q.graveyard
    d.check()


def test_seme_di_melagrana():
    d = Duel("Seme di melagrana", "")
    c = d.c
    p = d.p
    d.put("a", "Demetra")
    b = d.put("l", "Persefone")
    d.activate()
    assert b in p.attack and c.faith(b) == c.base(b) + 5
    d.check()


def test_fiaccole_di_ecate():
    d = Duel("Fiaccole di Ecate", "")
    c = d.c
    a = d.put("g", "Persefone")
    b = d.put("A", None)
    t = d.put("A", None)
    c.summon(a)
    assert c.faith(b) == 3 and c.faith(t) == 8
    d.check()


def test_spiga_di_eleusi():
    d = Duel("Spiga di Eleusi", "")
    c = d.c
    p = d.p
    a = d.put("r", "Seme di melagrana")
    b = d.put("r", "Seme di melagrana")
    c.send(a)
    c.send(b)
    d.activate()
    assert a in p.artifacts
    d.check()


def test_telesterion_di_eleusi():
    d = Duel("Telesterion di Eleusi", "")
    c = d.c
    p = d.p
    a = d.put("a", "Seminatrice di Eleusi")
    b = d.put("l", "Seme di melagrana")
    d.emit("on_turn_start")
    assert b in p.artifacts and c.force(a) == c.power(a) + 4
    d.check()


def test_solco_fertile():
    d = Duel("Solco fertile", "")
    p = d.p
    a = d.put("l", "Seme di melagrana")
    d.put("g", "Seme di melagrana")
    d.play()
    assert a in p.artifacts and len(p.hand) == 1
    d.check()


def test_ricerca_di_demetra():
    d = Duel("Ricerca di Demetra", "")
    p = d.p
    d.put("r", "Seme di melagrana")
    b = d.put("l", "Demetra")
    d.play()
    assert b in p.hand and p.temporary_inspiration == 4
    d.check()


def test_ospitalita_di_celeo():
    d = Duel("Ospitalità di Celeo", "")
    p = d.p
    d.put("a", "Seminatrice di Eleusi")
    b = d.put("h", "Demetra")
    d.play()
    assert b in p.attack
    d.check()


def test_terra_sterile():
    d = Duel("Terra sterile", "")
    c = d.c
    d.put("r", "Seme di melagrana")
    b = d.put("a", None)
    t = d.put("A", None)
    d.play()
    assert c.faith(b) == 12 and c.faith(t) == 8
    d.check()


def test_patto_delloltretomba():
    d = Duel("Patto dell’oltretomba", "")
    p = d.p
    d.put("a", "Persefone")
    b = d.put("h", "Ade")
    d.play()
    assert b in p.attack and len(p.hand) == 2
    d.check()


def test_ritorno_di_kore():
    d = Duel("Ritorno di Kore", "")
    c = d.c
    p = d.p
    a = d.put("a", "Demetra")
    b = d.put("g", "Persefone")
    d.play()
    assert b in p.attack and c.force(a) == c.base(a) + c.power(a) + 5
    d.check()


def test_mesi_senza_raccolto():
    d = Duel("Mesi senza raccolto", "")
    q = d.q
    e = d.e
    d.put("g", "Persefone")
    b = d.put("R", None)
    d.play()
    assert b in q.graveyard and dispatch(e, "draw_count", 1, 3) == 2
    d.check()


def test_primavera_a_eleusi():
    d = Duel("Primavera a Eleusi", "")
    p = d.p
    d.put("a", "Persefone")
    d.put("a", "Demetra")
    d.put("g", "Seme di melagrana")
    d.put("g", "Seme di melagrana")
    d.put("A", None)
    d.put("A", None)
    d.play()
    assert p.sin == 30 and len(p.hand) == 2
    d.check()


def test_mozzo_di_argo():
    d = Duel("Mozzo di Argo", "h")
    p = d.p
    a = d.put("l", "Rematore di Argo")
    d.play()
    assert a in p.hand
    d.check()


def test_rematore_di_argo():
    d = Duel("Rematore di Argo", "d")
    p = d.p
    d.put("a", None)
    d.promote()
    assert len(p.hand) == 1 and p.temporary_inspiration == 4
    d.check()


def test_vedetta_di_argo():
    d = Duel("Vedetta di Argo", "d")
    p = d.p
    d.put("a", None)
    b = d.put("l", "Rematore di Argo")
    d.promote()
    assert b in p.attack
    d.check()


def test_tifi_timoniere_di_argo():
    d = Duel("Tifi, timoniere di Argo", "")
    c = d.c
    p = d.p
    a = d.put("d", "Rematore di Argo")
    d.activate()
    assert a in p.attack and c.faith(a) == c.base(a) + 3
    d.check()


def test_castore_di_argo():
    d = Duel("Castore di Argo", "d")
    c = d.c
    u = d.u
    a = d.put("a", "Polluce di Argo")
    d.promote()
    assert c.force(u) == 10 and c.force(a) == 9
    d.check()


def test_polluce_di_argo():
    d = Duel("Polluce di Argo", "")
    c = d.c
    u = d.u
    a = d.put("d", "Castore di Argo")
    c.swap(u, a)
    assert c.faith(a) == c.base(a) + 5 and any((t.startswith("extra_attack") for t in c.cards[a].blessed))
    d.check()


def test_orfeo_di_argo():
    d = Duel("Orfeo di Argo", "d")
    c = d.c
    d.put("a", None)
    b = d.put("A", None)
    d.promote()
    assert c.disabled(b) and c.force(b) == 0
    d.check()


def test_atalanta_di_argo():
    d = Duel("Atalanta di Argo", "d")
    q = d.q
    d.put("a", None)
    b = d.put("D", None)
    d.promote()
    assert b in q.graveyard
    d.check()


def test_giasone_di_argo():
    d = Duel("Giasone di Argo", "h")
    p = d.p
    a = d.put("l", "Argo, nave parlante")
    d.play()
    assert a in p.artifacts
    d.check()


def test_medea_di_colchide():
    d = Duel("Medea di Colchide", "")
    p = d.p
    a = d.put("a", "Mozzo di Argo")
    b = d.put("g", "Castore di Argo")
    d.activate()
    assert a in p.hand and b in p.attack
    d.check()


def test_eracle_di_argo():
    d = Duel("Eracle di Argo", "d")
    q = d.q
    d.put("a", None)
    b = d.put("R", None)
    d.promote()
    assert b in q.graveyard and q.sin == 22
    d.check()


def test_remo_di_frassino():
    d = Duel("Remo di frassino", "")
    p = d.p
    d.put("a", None)
    b = d.put("h", "Castore di Argo")
    d.activate()
    assert b in p.defense
    d.check()


def test_argo_nave_parlante():
    d = Duel("Argo, nave parlante", "")
    p = d.p
    d.put("a", "Polluce di Argo")
    b = d.put("d", "Castore di Argo")
    t = d.put("l", "Giasone di Argo")
    d.activate()
    assert t in p.hand and b in p.attack
    d.check()


def test_vello_doro():
    d = Duel("Vello d’oro", "")
    c = d.c
    p = d.p
    a = d.put("a", "Polluce di Argo")
    b = d.put("d", "Castore di Argo")
    c.swap(a, b)
    assert c.force(b) == 16 and p.sin == 36
    d.check()


def test_porto_di_iolco():
    d = Duel("Porto di Iolco", "")
    c = d.c
    p = d.p
    a = d.put("a", "Polluce di Argo")
    b = d.put("d", "Castore di Argo")
    t = d.put("g", "Giasone di Argo")
    c.swap(a, b)
    assert t in p.attack
    d.check()


def test_cambio_ai_remi():
    d = Duel("Cambio ai remi", "")
    p = d.p
    d.put("a", "Polluce di Argo")
    b = d.put("d", "Castore di Argo")
    d.play()
    assert b in p.attack and len(p.hand) == 2
    d.check()


def test_volo_della_colomba():
    d = Duel("Volo della colomba", "")
    p = d.p
    d.put("a", "Mozzo di Argo")
    b = d.put("l", "Giasone di Argo")
    d.play()
    assert b in p.hand and len(p.hand) == 2
    d.check()


def test_rupi_simplegadi():
    d = Duel("Rupi Simplegadi", "")
    c = d.c
    q = d.q
    a = d.put("a", None)
    b = d.put("d", "Castore di Argo")
    t = d.put("A", None)
    v = d.put("D", None)
    c.swap(a, b)
    d.play()
    assert t in q.graveyard and v in q.graveyard
    d.check()


def test_canto_delle_sirene():
    d = Duel("Canto delle Sirene", "")
    q = d.q
    d.put("a", "Orfeo di Argo")
    d.put("D", "Muninn")
    d.put("D", "Huginn")
    d.play()
    assert len(q.hand) == 2
    d.check()


def test_erbe_della_colchide():
    d = Duel("Erbe della Colchide", "")
    p = d.p
    d.put("a", None)
    d.put("a", "Medea di Colchide")
    t = d.put("g", "Castore di Argo")
    d.play()
    assert t in p.attack
    d.check()


def test_sonno_del_drago():
    d = Duel("Sonno del drago", "")
    p = d.p
    u = d.u
    d.put("a", "Giasone di Argo")
    b = d.put("l", "Vello d’oro")
    d.play()
    assert b in p.artifacts and u in p.excommunicated
    d.check()


def test_ritorno_a_iolco():
    d = Duel("Ritorno a Iolco", "")
    c = d.c
    q = d.q
    d.put("r", "Vello d’oro")
    d.put("r", "Argo, nave parlante")
    t = d.put("a", "Castore di Argo")
    v = d.put("R", None)
    d.play()
    assert q.deck[0] == v and c.force(t) == c.power(t) + 7
    d.check()


def test_apprendista_di_dedalo():
    d = Duel("Apprendista di Dedalo", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("l", "Labirinto di Cnosso")
    c.send(u)
    assert a in p.hand
    d.check()


def test_esploratore_del_labirinto():
    d = Duel("Esploratore del Labirinto", "h")
    p = d.p
    a = d.put("l", "Minotauro del Labirinto")
    d.play()
    assert a in p.hand
    d.check()


def test_tessitrice_di_cnosso():
    d = Duel("Tessitrice di Cnosso", "h")
    p = d.p
    a = d.put("l", "Filo di Arianna")
    d.play()
    assert a in p.hand
    d.check()


def test_sentinella_del_labirinto():
    d = Duel("Sentinella del Labirinto", "d")
    p = d.p
    e = d.e
    a = d.put("a", None)
    assert dispatch(e, "prevent", 0, False, card=a, cause="effect") is not True
    d.promote()
    assert len(p.hand) == 2
    d.check()


def test_icaro():
    d = Duel("Icaro", "d")
    c = d.c
    p = d.p
    u = d.u
    d.put("a", None)
    d.promote()
    assert c.force(u) == c.power(u) + 6
    d.emit("on_turn_end")
    assert u in p.graveyard
    d.check()


def test_arianna():
    d = Duel("Arianna", "")
    c = d.c
    p = d.p
    a = d.put("a", None)
    b = d.put("h", "Icaro")
    c.take(a)
    assert b in p.attack
    d.check()


def test_dedalo():
    d = Duel("Dedalo", "h")
    p = d.p
    a = d.put("l", "Labirinto di Cnosso")
    d.play()
    assert p.building == a
    d.check()


def test_teseo():
    d = Duel("Teseo", "h")
    c = d.c
    q = d.q
    u = d.u
    a = d.put("A", "Minotauro del Labirinto")
    d.play()
    assert a in q.graveyard and c.force(u) == c.power(u) + 8
    d.check()


def test_minosse():
    d = Duel("Minosse", "")
    c = d.c
    a = d.put("a", "Huginn")
    b = d.put("A", None)
    c.take(a)
    assert c.faith(b) == 9
    d.check()


def test_minotauro_del_labirinto():
    d = Duel("Minotauro del Labirinto", "")
    c = d.c
    u = d.u
    assert c.force(u) == 16
    d.check()


def test_filo_di_arianna():
    d = Duel("Filo di Arianna", "")
    p = d.p
    a = d.put("a", "Teseo")
    d.activate()
    assert a in p.hand and len(p.hand) == 3
    d.check()


def test_ali_di_cera():
    d = Duel("Ali di cera", "")
    p = d.p
    d.put("a", None)
    b = d.put("d", None)
    d.activate()
    d.emit("on_turn_end")
    assert b in p.hand
    d.check()


def test_ascia_bipenne():
    d = Duel("Ascia bipenne", "h")
    c = d.c
    a = d.put("a", "Minotauro del Labirinto")
    d.play()
    assert c.force(a) == 26
    d.check()


def test_labirinto_di_cnosso():
    d = Duel("Labirinto di Cnosso", "")
    p = d.p
    a = d.put("a", None)
    b = d.put("h", "Minotauro del Labirinto")
    d.activate()
    assert a in p.hand and b in p.attack
    d.check()


def test_falsa_uscita():
    d = Duel("Falsa uscita", "")
    p = d.p
    q = d.q
    a = d.put("a", None)
    b = d.put("A", None)
    d.play()
    assert a in p.hand and b in q.hand
    d.check()


def test_gomito_del_corridoio():
    d = Duel("Gomito del corridoio", "")
    c = d.c
    p = d.p
    a = d.put("a", None)
    b = d.put("d", None)
    t = d.put("A", None)
    d.hit(t, a)
    assert b in p.attack and c.faith(b) == 10
    d.check()


def test_progetto_di_dedalo():
    d = Duel("Progetto di Dedalo", "")
    p = d.p
    d.put("b", "Labirinto di Cnosso")
    b = d.put("l", "Dedalo")
    d.play()
    assert b in p.attack
    d.check()


def test_vicolo_cieco():
    d = Duel("Vicolo cieco", "")
    q = d.q
    d.put("b", "Labirinto di Cnosso")
    b = d.put("A", None)
    d.play()
    assert b in q.excommunicated
    d.check()


def test_tributo_a_minosse():
    d = Duel("Tributo a Minosse", "")
    q = d.q
    d.put("a", "Minosse")
    b = d.put("D", None)
    d.play()
    assert b in q.graveyard and q.sin >= 13
    d.check()


def test_crollo_del_labirinto():
    d = Duel("Crollo del Labirinto", "")
    p = d.p
    q = d.q
    d.put("b", "Labirinto di Cnosso")
    d.put("R", None)
    t = d.put("R", None)
    v = d.put("l", "Teseo")
    d.play()
    assert v in p.attack and t in q.graveyard
    d.check()


def test_fuga_da_creta():
    d = Duel("Fuga da Creta", "")
    p = d.p
    d.put("a", None)
    d.put("a", None)
    d.play()
    assert len(p.hand) == 4 and p.temporary_inspiration == 6
    d.check()


def test_ruggito_nel_labirinto():
    d = Duel("Ruggito nel Labirinto", "")
    p = d.p
    q = d.q
    u = d.u
    d.put("a", "Minotauro del Labirinto")
    b = d.put("A", None)
    d.play()
    assert b in q.graveyard and u in p.excommunicated
    d.check()


def test_oracolo_di_delfi():
    d = Duel("Oracolo di Delfi", "h")
    p = d.p
    a = d.put("l", None)
    d.play()
    assert a in p.hand and len(p.graveyard) == 1
    d.check()


def test_egida_di_atena():
    d = Duel("Egida di Atena", "")
    p = d.p
    q = d.q
    e = d.e
    u = d.u
    a = d.put("a", None)
    b = d.put("A", "Muninn")
    assert respond(e, "target", 0, a, source=b, curse=False)
    assert u in p.graveyard and b in q.graveyard
    d.check()


def test_folgore_di_zeus():
    d = Duel("Folgore di Zeus", "")
    q = d.q
    d.put("a", None)
    d.put("r", None)
    d.put("b", None)
    d.put("A", None)
    d.put("R", None)
    d.put("B", None)
    d.play()
    assert len(q.excommunicated) == 3
    d.check()


def test_zeus_olimpio():
    d = Duel("Zeus Olimpio", "h")
    p = d.p
    q = d.q
    a = d.put("a", None)
    b = d.put("A", None)
    d.play()
    assert a in p.hand and b in q.graveyard
    d.check()


def test_custode_della_grotta():
    d = Duel("Custode della grotta", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("l", "Grotta celeste")
    c.send(u)
    assert a in p.hand
    d.check()


def test_suonatrice_di_kagura():
    d = Duel("Suonatrice di kagura", "h")
    p = d.p
    a = d.put("l", "Kagura dei passi lievi")
    d.play()
    assert a in p.hand
    d.check()


def test_miko_del_kagura():
    d = Duel("Miko del Kagura", "d")
    c = d.c
    a = d.put("a", None)
    b = d.put("h", "Kagura del ventaglio")
    d.play(b)
    assert c.faith(a) == 15
    d.check()


def test_intagliatore_di_maschere():
    d = Duel("Intagliatore di maschere", "h")
    p = d.p
    a = d.put("l", "Maschera del Kagura")
    d.play()
    assert a in p.artifacts
    d.check()


def test_ishikoridome():
    d = Duel("Ishikoridome", "h")
    p = d.p
    a = d.put("h", "Campanelli suzu")
    b = d.put("l", "Yata no Kagami")
    d.play()
    assert a in p.graveyard and b in p.artifacts
    d.check()


def test_ame_no_uzume():
    d = Duel("Ame no Uzume", "")
    p = d.p
    a = d.put("h", "Kagura del ventaglio")
    b = d.put("h", "Kagura delle campane")
    t = d.put("g", "Grotta celeste")
    d.play(a)
    d.play(b)
    d.activate()
    assert p.building == t and len(p.hand) >= 2
    d.check()


def test_omoikane():
    d = Duel("Omoikane", "h")
    p = d.p
    a = d.put("l", "Kagura dei passi lievi")
    b = d.put("l", "Kagura delle campane")
    d.play()
    assert a in p.hand and b in p.graveyard
    d.check()


def test_ame_no_tajikarao():
    d = Duel("Ame no Tajikarao", "h")
    q = d.q
    d.put("b", "Grotta celeste")
    d.put("g", "Kagura dei passi lievi")
    d.put("g", "Kagura delle campane")
    d.put("l", "Kagura del ventaglio")
    y = d.put("A", None)
    z = d.put("A", None)
    d.play()
    assert y in q.graveyard and z in q.graveyard
    d.check()


def test_amaterasu():
    d = Duel("Amaterasu", "l")
    c = d.c
    e = d.e
    u = d.u
    a = d.put("b", "Grotta celeste")
    d.put("r", "Yata no Kagami")
    t = d.put("H", "Mela del Peccato")
    c.as_source(a).summon(u)
    assert c.faith(u) == 20 and (not runtime_cards.can_play(e, 1, t)[0])
    d.check()


def test_campanelli_suzu():
    d = Duel("Campanelli suzu", "")
    p = d.p
    q = d.q
    a = d.put("h", "Kagura del ventaglio")
    d.play(a)
    assert p.sin == 37 and q.sin == 13
    d.check()


def test_maschera_del_kagura():
    d = Duel("Maschera del Kagura", "")
    p = d.p
    a = d.put("g", "Kagura del ventaglio")
    b = d.put("g", "Kagura delle campane")
    d.put("a", "Ame no Uzume")
    d.activate()
    assert a in p.hand and b in p.hand
    d.check()


def test_ramo_di_sakaki():
    d = Duel("Ramo di sakaki", "")
    p = d.p
    a = d.put("g", "Campanelli suzu")
    b = d.put("h", "Kagura del ventaglio")
    d.play(b)
    assert a in p.hand and p.temporary_inspiration == 3
    d.check()


def test_yata_no_kagami():
    d = Duel("Yata no Kagami", "")
    q = d.q
    e = d.e
    a = d.put("a", None)
    b = d.put("A", None)
    assert respond(e, "target", 0, a, source=b, curse=False)
    assert b in q.graveyard
    d.check()


def test_grotta_celeste():
    d = Duel("Grotta celeste", "")
    p = d.p
    u = d.u
    d.put("g", "Kagura dei passi lievi")
    d.put("g", "Kagura delle campane")
    d.put("g", "Kagura del ventaglio")
    v = d.put("l", "Amaterasu")
    d.activate()
    assert v in p.attack and u in p.graveyard and (len(p.excommunicated) == 3)
    d.check()


def test_kagura_dei_passi_lievi():
    d = Duel("Kagura dei passi lievi", "")
    p = d.p
    a = d.put("l", "Ame no Uzume")
    d.play()
    assert a in p.hand
    d.check()


def test_kagura_delle_campane():
    d = Duel("Kagura delle campane", "")
    p = d.p
    d.put("a", "Ame no Uzume")
    b = d.put("l", "Campanelli suzu")
    d.put("l", None)
    d.play()
    assert b in p.hand and len(p.hand) == 4
    d.check()


def test_kagura_del_ventaglio():
    d = Duel("Kagura del ventaglio", "")
    c = d.c
    a = d.put("a", None)
    d.put("g", "Kagura dei passi lievi")
    d.put("g", "Kagura delle campane")
    d.play()
    assert c.force(a) == 12
    d.check()


def test_risate_degli_innumerevoli_kami():
    d = Duel("Risate degli innumerevoli kami", "")
    p = d.p
    d.put("a", "Ame no Uzume")
    b = d.put("l", "Kagura dei passi lievi")
    t = d.put("l", "Kagura delle campane")
    d.play()
    assert b in p.hand and t in p.graveyard
    d.check()


def test_eclissi_sulla_pianura_celeste():
    d = Duel("Eclissi sulla pianura celeste", "")
    c = d.c
    d.put("b", "Grotta celeste")
    b = d.put("A", None)
    d.play()
    assert c.faith(b) == 8 and c.force(b) == 2
    d.check()


def test_luce_tra_le_rocce():
    d = Duel("Luce tra le rocce", "")
    p = d.p
    q = d.q
    d.put("r", "Yata no Kagami")
    d.put("g", "Kagura dei passi lievi")
    d.put("g", "Kagura delle campane")
    v = d.put("R", None)
    d.play()
    assert v in q.graveyard and len(p.hand) == 1
    d.check()


def test_kagura_dellalba():
    d = Duel("Kagura dell’alba", "")
    p = d.p
    a = d.put("g", "Ame no Uzume")
    b = d.put("g", "Kagura del ventaglio")
    d.play()
    assert a in p.attack and b in p.hand
    d.check()


def test_bagliore_dello_specchio():
    d = Duel("Bagliore dello specchio", "")
    q = d.q
    d.put("a", "Amaterasu")
    d.put("x", "Kagura dei passi lievi")
    d.put("x", "Kagura delle campane")
    d.put("R", None)
    d.put("A", None)
    d.play()
    assert q.sin == 20 and len(q.excommunicated) == 2
    d.check()


def test_vasaio_di_izumo():
    d = Duel("Vasaio di Izumo", "")
    c = d.c
    p = d.p
    u = d.u
    d.put("g", "Giara di sake")
    d.put("g", "Giara di sake")
    c.send(u)
    assert len(p.hand) == 2
    d.check()


def test_raccoglitore_di_riso():
    d = Duel("Raccoglitore di riso", "")
    c = d.c
    p = d.p
    u = d.u
    c.send(u)
    assert len(p.hand) == 1 and p.temporary_inspiration == 4
    d.check()


def test_mastro_del_sake():
    d = Duel("Mastro del sake", "h")
    p = d.p
    a = d.put("l", "Giara di sake")
    d.play()
    assert a in p.artifacts
    d.check()


def test_ashinazuchi():
    d = Duel("Ashinazuchi", "h")
    p = d.p
    d.put("r", "Giara di sake")
    b = d.put("l", "Tenazuchi")
    t = d.put("l", "Kushinada-hime")
    v = d.put("l", "Susanoo")
    d.play()
    assert b in p.attack and t in p.attack and (v in p.hand)
    d.check()


def test_tenazuchi():
    d = Duel("Tenazuchi", "h")
    p = d.p
    d.put("a", "Ashinazuchi")
    b = d.put("l", "Kushinada-hime")
    d.play()
    assert b in p.attack
    d.check()


def test_kushinada_hime():
    d = Duel("Kushinada-hime", "h")
    p = d.p
    a = d.put("l", "Susanoo")
    d.play()
    assert a in p.hand
    d.check()


def test_serpe_del_fiume_hi():
    d = Duel("Serpe del fiume Hi", "")
    c = d.c
    u = d.u
    a = d.put("r", "Giara di sake")
    c.send(a)
    assert c.force(u) == c.power(u) + 4
    d.check()


def test_fabbro_di_izumo():
    d = Duel("Fabbro di Izumo", "")
    c = d.c
    q = d.q
    a = d.put("r", "Giara di sake")
    b = d.put("R", None)
    c.send(a)
    assert b in q.graveyard
    d.check()


def test_susanoo():
    d = Duel("Susanoo", "h")
    c = d.c
    p = d.p
    q = d.q
    u = d.u
    a = d.put("a", "Yamata no Orochi")
    b = d.put("l", "Kusanagi")
    t = d.put("A", None)
    d.play()
    assert a in p.graveyard and t in q.graveyard and (b in p.artifacts) and (c.force(u) == 15)
    d.check()


def test_yamata_no_orochi():
    d = Duel("Yamata no Orochi", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("l", "Kusanagi")
    c.destroy(u)
    assert a in p.artifacts
    d.check()


def test_giara_di_sake():
    d = Duel("Giara di sake", "")
    c = d.c
    d.put("a", None)
    b = d.put("A", None)
    d.activate()
    assert c.force(b) == 2
    d.check()


def test_pettine_di_bambu():
    d = Duel("Pettine di bambù", "")
    p = d.p
    e = d.e
    a = d.put("a", "Kushinada-hime")
    b = d.put("h", "Susanoo")
    respond(e, "target", 0, a, source=None, curse=True)
    assert a in p.hand and b in p.attack
    d.check()


def test_otto_tini_di_izumo():
    d = Duel("Otto tini di Izumo", "")
    c = d.c
    p = d.p
    a = d.put("l", "Giara di sake")
    b = d.put("r", "Giara di sake")
    t = d.put("l", "Yamata no Orochi")
    d.activate()
    c.send(a)
    c.send(b)
    assert t in p.attack
    d.check()


def test_kusanagi():
    d = Duel("Kusanagi", "")
    c = d.c
    q = d.q
    a = d.put("a", "Susanoo")
    b = d.put("R", None)
    d.emit("on_this_card_kills_in_battle", a)
    assert b in q.graveyard and c.force(a) == 15
    d.check()


def test_recinto_degli_otto_varchi():
    d = Duel("Recinto degli otto varchi", "")
    c = d.c
    a = d.put("A", None)
    b = d.put("r", "Giara di sake")
    c.as_source(b).buff(a, 0, -4)
    assert c.faith(a) == 8
    d.check()


def test_fermentazione_del_riso():
    d = Duel("Fermentazione del riso", "")
    p = d.p
    d.put("l", "Giara di sake")
    d.put("l", "Giara di sake")
    d.put("a", "Mastro del sake")
    d.play()
    assert len(p.hand) == 2 and p.temporary_inspiration == 4
    d.check()


def test_pettine_tra_i_capelli():
    d = Duel("Pettine tra i capelli", "")
    p = d.p
    a = d.put("l", "Kushinada-hime")
    d.put("a", "Ashinazuchi")
    t = d.put("l", "Pettine di bambù")
    d.play()
    assert a in p.hand and t in p.artifacts
    d.check()


def test_torpore_del_serpente():
    d = Duel("Torpore del serpente", "")
    c = d.c
    q = d.q
    a = d.put("A", None)
    c.buff(a, 0, -4)
    d.play()
    assert a in q.excommunicated
    d.check()


def test_piena_del_fiume_hi():
    d = Duel("Piena del fiume Hi", "")
    c = d.c
    q = d.q
    a = d.put("A", None)
    c.buff(a, 0, -2)
    d.play()
    assert a in q.graveyard and q.sin >= 13
    d.check()


def test_coda_recisa():
    d = Duel("Coda recisa", "")
    p = d.p
    q = d.q
    d.put("a", "Yamata no Orochi")
    b = d.put("R", None)
    t = d.put("g", "Susanoo")
    d.play()
    assert b in q.graveyard and t in p.hand
    d.check()


def test_spada_nella_coda():
    d = Duel("Spada nella coda", "")
    p = d.p
    u = d.u
    d.put("g", "Giara di sake")
    d.put("g", "Giara di sake")
    t = d.put("g", "Susanoo")
    d.play()
    assert t in p.attack and u in p.excommunicated
    d.check()


def test_otto_teste_assopite():
    d = Duel("Otto teste assopite", "")
    c = d.c
    p = d.p
    d.put("h", "Giara di sake")
    d.put("h", "Giara di sake")
    t = d.put("l", "Yamata no Orochi")
    v = d.put("A", None)
    d.play()
    assert t in p.attack and c.force(v) == 0
    d.check()


def test_pellegrino_al_torii():
    d = Duel("Pellegrino al torii", "")
    c = d.c
    p = d.p
    u = d.u
    c.send(u)
    assert p.sin == 37 and len(p.hand) == 1
    d.check()


def test_custode_del_temizuya():
    d = Duel("Custode del temizuya", "h")
    p = d.p
    a = d.put("l", "Torpore del serpente")
    d.play()
    assert a in p.graveyard and p.sin == 37
    d.check()


def test_portatrice_di_sale():
    d = Duel("Portatrice di sale", "")
    c = d.c
    u = d.u
    c.heal(5)
    assert c.faith(u) == c.base(u) + 5
    d.check()


def test_intrecciatore_di_corde():
    d = Duel("Intrecciatore di corde", "h")
    p = d.p
    a = d.put("l", "Shimenawa")
    d.play()
    assert a in p.artifacts
    d.check()


def test_volpe_bianca_di_inari():
    d = Duel("Volpe bianca di Inari", "d")
    p = d.p
    d.put("a", None)
    b = d.put("l", "Misogi del mattino")
    d.promote()
    assert b in p.hand
    d.check()


def test_sacerdote_del_grande_harae():
    d = Duel("Sacerdote del grande harae", "")
    p = d.p
    d.put("h", "Torpore del serpente")
    d.activate()
    assert p.sin == 35 and len(p.hand) == 2
    d.check()


def test_seoritsuhime():
    d = Duel("Seoritsuhime", "")
    c = d.c
    q = d.q
    a = d.put("R", None)
    c.heal(5)
    assert a in q.graveyard
    d.check()


def test_inari():
    d = Duel("Inari", "h")
    p = d.p
    a = d.put("l", "Volpe bianca di Inari")
    b = d.put("l", "Volpe bianca di Inari")
    d.put("a", None)
    d.play()
    assert a in p.defense and b in p.defense
    d.check()


def test_izanagi():
    d = Duel("Izanagi", "")
    p = d.p
    d.put("g", "Torpore del serpente")
    d.put("g", "Corrente verso il mare")
    d.put("g", "Pietra all’ingresso di Yomi")
    v = d.put("h", "Izanami di Yomi")
    d.activate()
    assert v in p.attack and p.sin == 28 and (len(p.hand) == 3)
    d.check()


def test_izanami_di_yomi():
    d = Duel("Izanami di Yomi", "")
    c = d.c
    p = d.p
    q = d.q
    a = d.put("g", "Torpore del serpente")
    c.ban(a)
    d.activate()
    assert q.sin == 14 and p.sin == 43 and (a in p.hand)
    d.check()


def test_mestolo_rituale():
    d = Duel("Mestolo rituale", "")
    p = d.p
    u = d.u
    d.activate()
    assert p.sin == 35 and u in p.graveyard
    d.check()


def test_katashiro_di_carta():
    d = Duel("Katashiro di carta", "")
    c = d.c
    p = d.p
    q = d.q
    u = d.u
    c.sin(12, False)
    assert p.sin == 40 and q.sin == 22 and (u in p.excommunicated)
    d.check()


def test_shimenawa():
    d = Duel("Shimenawa", "h")
    c = d.c
    a = d.put("a", None)
    d.play()
    c.heal(3)
    assert c.force(a) == 9
    d.check()


def test_santuario_sul_torrente():
    d = Duel("Santuario sul torrente", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("l", "Izanagi")
    c.heal(9)
    d.activate()
    assert a in p.attack and c.counters(u, "Purificazione") == 2
    d.check()


def test_misogi_del_mattino():
    d = Duel("Misogi del mattino", "")
    p = d.p
    a = d.put("l", "Santuario sul torrente")
    d.play()
    assert a in p.hand and p.sin == 37
    d.check()


def test_misogi_della_cascata():
    d = Duel("Misogi della cascata", "")
    p = d.p
    a = d.put("g", "Torpore del serpente")
    d.play()
    assert a in p.excommunicated and p.sin == 35 and (len(p.hand) == 2)
    d.check()


def test_sale_sulla_soglia():
    d = Duel("Sale sulla soglia", "")
    p = d.p
    q = d.q
    e = d.e
    a = d.put("H", "Corrente verso il mare")
    assert respond(e, "curse", 0, a)
    assert a in q.excommunicated and p.sin == 36
    d.check()


def test_corrente_verso_il_mare():
    d = Duel("Corrente verso il mare", "")
    c = d.c
    q = d.q
    a = d.put("R", None)
    c.heal(5)
    d.play()
    assert a in q.excommunicated
    d.check()


def test_pietra_allingresso_di_yomi():
    d = Duel("Pietra all’ingresso di Yomi", "")
    q = d.q
    e = d.e
    a = d.put("G", None)
    d.put("G", None)
    assert respond(e, "summon", 0, a, from_zone="graveyard")
    assert len(q.excommunicated) == 2
    d.check()


def test_grande_purificazione_di_fine_anno():
    d = Duel("Grande purificazione di fine anno", "")
    c = d.c
    p = d.p
    d.put("g", "Torpore del serpente")
    d.put("g", "Corrente verso il mare")
    t = d.put("l", "Santuario sul torrente")
    d.play()
    assert p.building == t and c.counters(t, "Purificazione") == 8
    d.check()


def test_marea_di_impurita():
    d = Duel("Marea di impurità", "")
    p = d.p
    q = d.q
    u = d.u
    d.put("x", "Torpore del serpente")
    d.put("x", "Corrente verso il mare")
    d.put("x", "Pietra all’ingresso di Yomi")
    v = d.put("R", None)
    d.play()
    assert v in q.graveyard and q.sin == 14 and (u in p.excommunicated)
    d.check()


def test_misogi_dei_tre_luminari():
    d = Duel("Misogi dei tre luminari", "")
    p = d.p
    d.put("a", "Izanagi")
    b = d.put("l", "Grotta celeste")
    t = d.put("l", "Tsukuyomi")
    d.play()
    assert p.building == b and t in p.attack
    d.check()


def test_tsukuyomi():
    d = Duel("Tsukuyomi", "")
    p = d.p
    a = d.put("g", "Torpore del serpente")
    b = d.put("h", "Kagura del ventaglio")
    d.play(b)
    assert a in p.hand
    d.check()


def test_yasakani_no_magatama():
    d = Duel("Yasakani no Magatama", "")
    p = d.p
    d.put("h", "Campanelli suzu")
    b = d.put("l", "Yata no Kagami")
    d.activate()
    assert b in p.artifacts
    d.check()


def test_offerta_al_santuario():
    d = Duel("Offerta al santuario", "")
    p = d.p
    d.put("r", None)
    b = d.put("l", "Kagura dei passi lievi")
    d.play()
    assert b in p.hand and len(p.hand) == 3
    d.check()


def test_tre_tesori_imperiali():
    d = Duel("Tre tesori imperiali", "")
    q = d.q
    d.put("r", "Yata no Kagami")
    d.put("r", "Kusanagi")
    d.put("r", "Yasakani no Magatama")
    d.put("A", None)
    d.put("R", None)
    d.play()
    assert len(q.excommunicated) == 2 and q.sin == 16
    d.check()


def test_danza_degli_spiriti():
    d = Duel("Danza degli spiriti", "")
    p = d.p
    e = d.e
    a = d.put("h", "Kagura del ventaglio")
    b = d.put("h", "Kagura delle campane")
    t = d.put("h", "Torpore del serpente")
    d.play(a)
    d.play(b)
    assert len(p.hand) == 2 and (not runtime_cards.can_play(e, 0, t)[0])
    d.check()


def test_purificazione_dell_anima():
    d = Duel("Purificazione dell'anima", "h")
    c = d.c
    p = d.p
    q = d.q
    d.play()
    c.heal(1)
    assert p.sin == 29 and q.sin == 10
    d.e.state.phase = 'active'
    c.heal(7)
    assert p.sin == 22 and q.sin == 17
    d.check()


def test_servitore_di_uruk():
    d = Duel("Servitore di Uruk", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("l", "Prima Porta del Kur")
    c.send(u)
    assert a in p.hand
    d.check()


def test_custode_dei_paramenti():
    d = Duel("Custode dei paramenti", "h")
    p = d.p
    a = d.put("l", "Collana di lapislazzuli")
    d.play()
    assert a in p.hand
    d.check()


def test_cantatrice_di_lamentazioni():
    d = Duel("Cantatrice di lamentazioni", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("h", "Corona della steppa")
    c.send(a)
    assert p.sin == 36 and c.faith(u) == c.base(u) + 4
    d.check()


def test_neti_custode_delle_porte():
    d = Duel("Neti, custode delle porte", "h")
    p = d.p
    a = d.put("l", "Prima Porta del Kur")
    b = d.put("l", "Seconda Porta del Kur")
    d.play()
    assert a in p.hand and b in p.graveyard
    d.check()


def test_ninshubur():
    d = Duel("Ninshubur", "h")
    p = d.p
    a = d.put("l", "Inanna")
    d.play()
    assert a in p.hand
    d.check()


def test_galla_inseguitore():
    d = Duel("Galla inseguitore", "")
    c = d.c
    u = d.u
    a = d.put("h", "Prima Porta del Kur")
    d.play(a)
    assert c.force(u) == c.power(u) + 3
    d.check()


def test_dumuzi():
    d = Duel("Dumuzi", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("g", "Inanna")
    c.send(u)
    assert a in p.attack
    d.check()


def test_geshtinanna():
    d = Duel("Geshtinanna", "")
    p = d.p
    e = d.e
    u = d.u
    a = d.put("a", "Dumuzi")
    assert dispatch(e, "prevent", 0, False, card=a, cause="effect")
    assert u in p.graveyard
    d.check()


def test_inanna():
    d = Duel("Inanna", "")
    p = d.p
    d.put("h", "Corona della steppa")
    b = d.put("l", "Prima Porta del Kur")
    t = d.put("l", "Seconda Porta del Kur")
    d.activate()
    assert b in p.hand and t in p.hand
    d.check()


def test_ereshkigal():
    d = Duel("Ereshkigal", "")
    p = d.p
    q = d.q
    d.put("g", "Prima Porta del Kur")
    d.put("g", "Seconda Porta del Kur")
    t = d.put("A", None)
    v = d.put("R", None)
    d.activate()
    assert len(p.excommunicated) == 2 and t in q.graveyard and (v in q.graveyard)
    d.check()


def test_corona_della_steppa():
    d = Duel("Corona della steppa", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("h", "Inanna")
    c.send(u)
    assert a in p.attack
    d.check()


def test_collana_di_lapislazzuli():
    d = Duel("Collana di lapislazzuli", "h")
    c = d.c
    p = d.p
    u = d.u
    c.send(u)
    assert len(p.hand) == 2
    d.check()


def test_verga_e_corda():
    d = Duel("Verga e corda", "")
    p = d.p
    d.put("g", "Corona della steppa")
    d.put("g", "Collana di lapislazzuli")
    d.put("a", "Inanna")
    d.activate()
    assert len(p.hand) == 2
    d.check()


def test_palazzo_di_ganzer():
    d = Duel("Palazzo di Ganzer", "")
    p = d.p
    q = d.q
    d.put("g", "Seconda Porta del Kur")
    b = d.put("h", "Prima Porta del Kur")
    d.play(b)
    assert q.sin == 12 and len(p.hand) == 1
    d.check()


def test_prima_porta_del_kur():
    d = Duel("Prima Porta del Kur", "")
    p = d.p
    a = d.put("l", "Seconda Porta del Kur")
    d.play()
    assert a in p.hand
    d.check()


def test_seconda_porta_del_kur():
    d = Duel("Seconda Porta del Kur", "")
    c = d.c
    q = d.q
    d.put("g", "Prima Porta del Kur")
    b = d.put("A", None)
    t = d.put("R", None)
    d.play()
    assert c.faith(b) == 8 and t in q.graveyard
    d.check()


def test_terza_porta_del_kur():
    d = Duel("Terza Porta del Kur", "")
    p = d.p
    d.put("h", "Collana di lapislazzuli")
    d.put("g", "Palazzo di Ganzer")
    d.play()
    assert len(p.hand) == 5
    d.check()


def test_quarta_porta_del_kur():
    d = Duel("Quarta Porta del Kur", "")
    q = d.q
    d.put("g", "Prima Porta del Kur")
    d.put("g", "Seconda Porta del Kur")
    t = d.put("R", None)
    v = d.put("R", None)
    d.play()
    assert t in q.graveyard and v in q.graveyard
    d.check()


def test_quinta_porta_del_kur():
    d = Duel("Quinta Porta del Kur", "")
    p = d.p
    d.put("g", "Prima Porta del Kur")
    d.put("g", "Seconda Porta del Kur")
    d.put("g", "Terza Porta del Kur")
    v = d.put("g", "Inanna")
    d.play()
    assert p.sin == 31 and v in p.attack
    d.check()


def test_sesta_porta_del_kur():
    d = Duel("Sesta Porta del Kur", "")
    p = d.p
    q = d.q
    d.put("g", "Prima Porta del Kur")
    d.put("g", "Seconda Porta del Kur")
    d.put("g", "Terza Porta del Kur")
    d.put("g", "Quarta Porta del Kur")
    y = d.put("A", None)
    z = d.put("l", "Ereshkigal")
    d.play()
    assert y in q.excommunicated and z in p.attack
    d.check()


def test_settima_porta_del_kur():
    d = Duel("Settima Porta del Kur", "")
    q = d.q
    d.put("g", "Prima Porta del Kur")
    d.put("g", "Seconda Porta del Kur")
    d.put("g", "Terza Porta del Kur")
    d.put("g", "Quarta Porta del Kur")
    d.put("g", "Quinta Porta del Kur")
    d.put("g", "Sesta Porta del Kur")
    d.put("A", None)
    d.put("R", None)
    d.play()
    assert q.sin == 20 and len(q.excommunicated) == 2
    d.check()


def test_risalita_di_inanna():
    d = Duel("Risalita di Inanna", "")
    p = d.p
    u = d.u
    d.put("g", "Prima Porta del Kur")
    d.put("g", "Seconda Porta del Kur")
    d.put("g", "Terza Porta del Kur")
    v = d.put("g", "Inanna")
    d.play()
    assert v in p.attack and u in p.excommunicated
    d.check()


def test_muratore_di_uruk():
    d = Duel("Muratore di Uruk", "h")
    p = d.p
    a = d.put("l", "Mura di Uruk")
    d.play()
    assert a in p.hand
    d.check()


def test_cacciatore_delle_steppe():
    d = Duel("Cacciatore delle steppe", "")
    c = d.c
    u = d.u
    a = d.put("A", None)
    d.hit(u, a)
    assert c.faith(a) == 3
    d.check()


def test_barcaiolo_urshanabi():
    d = Duel("Barcaiolo Urshanabi", "h")
    p = d.p
    a = d.put("g", None)
    b = d.put("l", "Pianta della giovinezza")
    d.play()
    assert b in p.hand and a in p.excommunicated
    d.check()


def test_shamhat():
    d = Duel("Shamhat", "h")
    p = d.p
    d.put("b", "Mura di Uruk")
    b = d.put("l", "Enkidu")
    d.play()
    assert b in p.attack
    d.check()


def test_boscaiolo_dei_cedri():
    d = Duel("Boscaiolo dei cedri", "")
    q = d.q
    a = d.put("R", None)
    d.emit("on_this_card_kills_in_battle")
    assert a in q.graveyard
    d.check()


def test_siduri_la_taverniera():
    d = Duel("Siduri, la taverniera", "")
    c = d.c
    u = d.u
    b = d.put("d", None)
    d.emit("on_turn_end")
    assert c.faith(u) == c.base(u) + 4 and c.faith(b) == 16
    d.check()


def test_ninsun():
    d = Duel("Ninsun", "h")
    p = d.p
    d.put("a", "Enkidu")
    b = d.put("l", "Gilgamesh")
    d.play()
    assert b in p.attack
    d.check()


def test_enkidu():
    d = Duel("Enkidu", "d")
    c = d.c
    u = d.u
    a = d.put("a", None)
    b = d.put("A", None)
    c.cards[u].current_faith = 10
    d.hit(b, a)
    assert c.faith(a) == 12 and c.faith(u) == 4
    d.check()


def test_humbaba():
    d = Duel("Humbaba", "")
    c = d.c
    u = d.u
    a = d.put("A", None)
    d.hit(a, u)
    assert c.faith(a) == 2
    d.check()


def test_toro_celeste():
    d = Duel("Toro celeste", "")
    c = d.c
    u = d.u
    a = d.put("A", None)
    b = d.put("D", None)
    d.hit(u, a)
    assert c.faith(b) == 7
    d.check()


def test_gilgamesh():
    d = Duel("Gilgamesh", "")
    c = d.c
    u = d.u
    a = d.put("d", "Enkidu")
    d.emit("on_enter_field", a)
    assert c.force(u) == c.power(u) + 6 and c.faith(a) == c.base(a) + 6
    d.check()


def test_ascia_dei_cedri():
    d = Duel("Ascia dei cedri", "")
    c = d.c
    a = d.put("a", None)
    d.put("d", None)
    assert c.force(a) == 10
    d.check()


def test_pali_da_traghetto():
    d = Duel("Pali da traghetto", "")
    c = d.c
    e = d.e
    d.put("a", None)
    b = d.put("d", None)
    e.effect_controller = 1
    assert dispatch(e, "prevent", 0, False, card=b, cause="effect")
    assert c.faith(b) == 17
    d.check()


def test_pianta_della_giovinezza():
    d = Duel("Pianta della giovinezza", "")
    p = d.p
    u = d.u
    a = d.put("g", "Enkidu")
    d.activate()
    assert a in p.attack and u in p.excommunicated
    d.check()


def test_mura_di_uruk():
    d = Duel("Mura di Uruk", "")
    p = d.p
    d.put("a", "Enkidu")
    b = d.put("h", "Gilgamesh")
    d.activate()
    assert b in p.attack
    d.check()


def test_pane_e_birra():
    d = Duel("Pane e birra", "")
    c = d.c
    p = d.p
    d.put("a", "Enkidu")
    b = d.put("d", None)
    d.play()
    assert len(p.hand) == 2 and c.faith(b) == 16
    d.check()


def test_sogno_della_scure():
    d = Duel("Sogno della scure", "")
    p = d.p
    a = d.put("l", "Ninsun")
    d.play()
    assert a in p.hand
    d.check()


def test_patto_dei_compagni():
    d = Duel("Patto dei compagni", "")
    p = d.p
    a = d.put("h", "Gilgamesh")
    b = d.put("l", "Enkidu")
    d.play()
    assert a in p.attack and b in p.hand
    d.check()


def test_ruggito_nella_foresta():
    d = Duel("Ruggito nella foresta", "")
    q = d.q
    a = d.put("A", None)
    d.play()
    assert a in q.graveyard
    d.check()


def test_tredici_venti_di_shamash():
    d = Duel("Tredici venti di Shamash", "")
    c = d.c
    a = d.put("A", None)
    d.play()
    assert c.force(a) == 0
    d.check()


def test_abbattimento_dei_cedri():
    d = Duel("Abbattimento dei cedri", "")
    q = d.q
    d.put("a", None)
    d.put("d", None)
    t = d.put("R", None)
    v = d.put("R", None)
    d.play()
    assert t in q.graveyard and v in q.graveyard
    d.check()


def test_viaggio_oltre_le_acque_della_morte():
    d = Duel("Viaggio oltre le acque della morte", "")
    p = d.p
    d.put("g", "Enkidu")
    b = d.put("l", "Gilgamesh")
    t = d.put("l", "Pianta della giovinezza")
    d.play()
    assert b in p.attack and t in p.artifacts
    d.check()


def test_scavatore_di_canali():
    d = Duel("Scavatore di canali", "")
    c = d.c
    u = d.u
    d.put("r", None)
    c.send(u)
    assert c.total("Acqua") == 3
    d.check()


def test_vasaia_di_eridu():
    d = Duel("Vasaia di Eridu", "h")
    c = d.c
    p = d.p
    a = d.put("l", "Vaso dell’Abzu")
    d.play()
    assert a in p.artifacts and c.total("Acqua") == 3
    d.check()


def test_portatore_dacqua():
    d = Duel("Portatore d’acqua", "d")
    c = d.c
    d.put("a", None)
    d.put("r", None)
    d.promote()
    assert c.total("Acqua") == 5
    d.check()


def test_scriba_delle_piene():
    d = Duel("Scriba delle piene", "")
    c = d.c
    p = d.p
    a = d.put("r", None)
    c.add(a, "Acqua", 5)
    c.spend("Acqua", 4)
    assert len(p.hand) == 3
    d.check()


def test_adapa_saggio_di_eridu():
    d = Duel("Adapa, saggio di Eridu", "")
    c = d.c
    p = d.p
    a = d.put("r", None)
    b = d.put("r", None)
    c.add(a, "Acqua", 3)
    d.activate()
    assert p.sin == 34 and c.counters(b, "Acqua") == 3
    d.check()


def test_guardiano_delle_chiuse():
    d = Duel("Guardiano delle chiuse", "")
    c = d.c
    u = d.u
    a = d.put("r", None)
    b = d.put("A", None)
    c.add(a, "Acqua", 1)
    d.hit(b, u)
    assert c.faith(u) == c.base(u) and (not c.total("Acqua"))
    d.check()


def test_apkallu_delle_sorgenti():
    d = Duel("Apkallu delle sorgenti", "h")
    c = d.c
    p = d.p
    d.put("r", None)
    d.put("r", None)
    d.put("r", None)
    d.play()
    assert c.total("Acqua") == 6 and len(p.hand) == 2
    d.check()


def test_utnapishtim():
    d = Duel("Utnapishtim", "")
    c = d.c
    p = d.p
    a = d.put("a", None)
    b = d.put("r", None)
    c.add(b, "Acqua", 2)
    c.destroy(a)
    assert a in p.hand and c.total("Acqua") == 0
    d.check()


def test_enki():
    d = Duel("Enki", "")
    c = d.c
    p = d.p
    d.put("r", None)
    d.put("r", None)
    t = d.put("g", "Argilla bagnata")
    d.emit("on_turn_start")
    d.activate()
    assert c.total("Acqua") == 1 and t in p.hand
    d.check()


def test_adad_signore_dei_temporali():
    d = Duel("Adad, signore dei temporali", "h")
    c = d.c
    a = d.put("r", None)
    b = d.put("A", None)
    c.add(a, "Acqua", 3)
    d.play()
    assert c.faith(b) == 6
    d.check()


def test_adad_chooses_artifact_once_for_all_saints():
    for stock in (1, 5):
        d = Duel("Adad, signore dei temporali", "h")
        first, second, chosen = [d.put("r") for _ in range(3)]
        enemies = [d.put("A"), d.put("D"), d.put("A")]
        for uid, amount in zip((first, second, chosen), (4, 2, stock)):
            d.c.add(uid, "Acqua", amount)
        prompts = []

        def choose(side, source, kind, stock_by_card, minimum, maximum):
            prompts.append((stock_by_card, minimum, maximum))
            return {chosen: min(3, stock), first: max(0, 3 - stock)}

        d.e.choose_counters = choose
        d.play()
        assert prompts == [({first: 4, second: 2, chosen: stock}, 1, 6 + stock)]
        assert d.c.counters(chosen, "Acqua") == max(0, stock - 3)
        assert d.c.counters(first, "Acqua") == (2 if stock == 1 else 4)
        assert d.c.counters(second, "Acqua") == 2
        assert all(d.c.faith(uid) == 6 for uid in enemies)
        d.check()


def test_vaso_dellabzu():
    d = Duel("Vaso dell’Abzu", "h")
    c = d.c
    a = d.put("a", None)
    d.play()
    d.activate()
    assert c.faith(a) == 17 and c.total("Acqua") == 2
    d.check()


def test_canale_dirrigazione():
    d = Duel("Canale d’irrigazione", "")
    c = d.c
    d.put("r", None)
    d.emit("on_turn_start")
    assert c.total("Acqua") == 2
    d.check()


def test_chiusa_di_mattoni():
    d = Duel("Chiusa di mattoni", "")
    c = d.c
    q = d.q
    u = d.u
    a = d.put("R", None)
    c.add(u, "Acqua", 2)
    d.activate()
    assert a in q.graveyard
    d.check()


def test_barca_del_diluvio():
    d = Duel("Barca del diluvio", "")
    c = d.c
    q = d.q
    u = d.u
    a = d.put("A", None)
    c.add(u, "Acqua", 3)
    d.activate()
    assert a in q.excommunicated and q.sin == 22
    d.check()


def test_barca_split_payment():
    d = Duel("Barca del diluvio")
    other = d.put("r")
    d.put("r")
    target = d.put("A")
    d.c.add(d.u, "Acqua", 4)
    d.c.add(other, "Acqua", 3)
    prompts = []

    def choose(side, source, kind, stock, minimum, maximum):
        prompts.append((stock, minimum, maximum))
        return {other: 2, d.u: 1}

    d.e.choose_counters = choose
    d.activate()
    assert prompts == [({d.u: 4, other: 3}, 3, 3)]
    assert d.c.counters(d.u, "Acqua") == 3
    assert d.c.counters(other, "Acqua") == 1
    assert target in d.q.excommunicated
    d.check()


def test_tempio_di_eridu():
    d = Duel("Tempio di Eridu", "h")
    c = d.c
    p = d.p
    q = d.q
    a = d.put("l", "Canale d’irrigazione")
    d.play()
    c.add(a, "Acqua", 2)
    c.spend("Acqua", 2)
    assert a in p.artifacts and q.sin == 12
    d.check()


def test_argilla_bagnata():
    d = Duel("Argilla bagnata", "")
    c = d.c
    a = d.put("r", None)
    d.play()
    assert c.faith(a) == 16 and c.total("Acqua") == 3
    d.check()


def test_confluenza_dei_fiumi():
    d = Duel("Confluenza dei fiumi", "")
    c = d.c
    a = d.put("r", None)
    b = d.put("r", None)
    c.add(a, "Acqua", 4)
    d.play()
    assert c.counters(b, "Acqua") == 8
    d.check()


def test_breccia_nellargine():
    d = Duel("Breccia nell’argine", "")
    c = d.c
    a = d.put("r", None)
    b = d.put("A", None)
    c.add(a, "Acqua", 3)
    d.play()
    assert c.faith(b) == 3
    d.check()


def test_tavoletta_delle_maree():
    d = Duel("Tavoletta delle maree", "")
    c = d.c
    p = d.p
    a = d.put("l", "Vaso dell’Abzu")
    b = d.put("r", None)
    c.add(b, "Acqua")
    d.play()
    assert a in p.hand and len(p.hand) == 3
    d.check()


def test_siccita_dei_campi():
    d = Duel("Siccità dei campi", "")
    c = d.c
    q = d.q
    a = d.put("r", None)
    b = d.put("R", None)
    t = d.put("B", None)
    c.add(a, "Acqua", 2)
    d.play()
    assert b in q.graveyard and t in q.graveyard
    d.check()


def test_piena_delleufrate():
    d = Duel("Piena dell’Eufrate", "")
    c = d.c
    q = d.q
    a = d.put("r", None)
    d.put("A", None)
    d.put("A", None)
    c.add(a, "Acqua", 4)
    d.play()
    assert len(q.hand) == 2 and q.sin == 18
    d.check()


def test_diluvio_di_shuruppak():
    d = Duel("Diluvio di Shuruppak", "")
    c = d.c
    p = d.p
    q = d.q
    a = d.put("r", None)
    b = d.put("a", "Utnapishtim")
    t = d.put("A", None)
    v = d.put("l", "Adad, signore dei temporali")
    c.add(a, "Acqua", 8)
    d.play()
    assert b in p.attack and t in q.graveyard and (v in p.attack)
    d.check()


def test_shamash():
    d = Duel("Shamash", "")
    p = d.p
    d.activate()
    assert len(p.hand) == 3
    d.check()


def test_sigillo_cilindrico():
    d = Duel("Sigillo cilindrico", "h")
    c = d.c
    u = d.u
    a = d.put("r", None)
    c.send(u)
    assert c.counters(a, "Acqua") == 4
    d.check()


def test_decreto_sulla_tavoletta():
    d = Duel("Decreto sulla tavoletta", "")
    p = d.p
    d.put("h", "Corona della steppa")
    b = d.put("l", "Neti, custode delle porte")
    d.play()
    assert b in p.hand
    d.check()


def test_marduk_campione_di_babilonia():
    d = Duel("Marduk, campione di Babilonia", "h")
    c = d.c
    q = d.q
    u = d.u
    d.put("r", None)
    d.put("r", None)
    d.put("A", None)
    d.put("R", None)
    d.play()
    assert c.force(u) == 14 and len(q.excommunicated) == 2
    d.check()


def test_la_legge_del_kur():
    d = Duel("La legge del Kur", "")
    p = d.p
    a = d.put("g", "Concentrazione")
    d.activate()
    assert a in p.excommunicated and len(p.hand) == 2
    d.check()


def test_le_acque_primordiali():
    d = Duel("Le acque primordiali", "")
    c = d.c
    a = d.put("r", None)
    c.add(a, "Acqua", 3)
    d.emit("on_turn_end")
    assert c.total("Acqua") == 5
    d.check()


def test_custode_del_latte():
    d = Duel("Custode del latte", "")
    c = d.c
    u = d.u
    d.put("r", None)
    c.send(u)
    assert c.total("Nettare") == 3
    d.check()


def test_deva_della_riva_orientale():
    d = Duel("Deva della riva orientale", "h")
    p = d.p
    a = d.put("l", "Asura della riva occidentale")
    d.play()
    assert a in p.hand
    d.check()


def test_asura_della_riva_occidentale():
    d = Duel("Asura della riva occidentale", "h")
    p = d.p
    d.put("a", "Deva della riva orientale")
    b = d.put("l", "Monte Mandara")
    d.play()
    assert b in p.artifacts
    d.check()


def test_deva_della_corda():
    d = Duel("Deva della corda", "")
    c = d.c
    p = d.p
    d.put("r", None)
    b = d.put("h", "Asura della corda")
    d.play(b)
    assert len(p.hand) == 1 and c.total("Nettare") == 2
    d.check()


def test_asura_della_corda():
    d = Duel("Asura della corda", "")
    c = d.c
    q = d.q
    d.put("r", None)
    b = d.put("h", "Deva della corda")
    d.play(b)
    assert q.sin == 14 and c.total("Nettare") == 2
    d.check()


def test_kurma_sostegno_del_monte():
    d = Duel("Kurma, sostegno del monte", "h")
    p = d.p
    a = d.put("l", "Monte Mandara")
    d.play()
    assert a in p.artifacts
    d.check()


def test_vasuki():
    d = Duel("Vasuki", "")
    c = d.c
    p = d.p
    d.put("a", "Deva della riva orientale")
    b = d.put("d", "Asura della riva occidentale")
    d.put("r", None)
    d.activate()
    assert b in p.attack and c.total("Nettare") == 4
    d.check()


def test_dhanvantari():
    d = Duel("Dhanvantari", "h")
    c = d.c
    a = d.put("l", "Vaso di amrita")
    b = d.put("r", None)
    c.add(b, "Nettare", 3)
    d.play()
    assert c.counters(a, "Nettare") == 5
    d.check()


def test_mohini():
    d = Duel("Mohini", "")
    c = d.c
    a = d.put("a", "Deva della riva orientale")
    b = d.put("A", None)
    t = d.put("r", None)
    c.add(t, "Nettare", 2)
    d.activate()
    assert c.force(a) == 6 and c.faith(b) == 6
    d.check()


def test_shiva_gola_blu():
    d = Duel("Shiva, gola blu", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("h", "Veleno Halahala")
    d.put("A", None)
    d.play(a)
    assert p.sin == 40 and c.force(u) == c.power(u) + 8
    d.check()


def test_vishnu():
    d = Duel("Vishnu", "h")
    p = d.p
    a = d.put("g", "Deva della corda")
    b = d.put("g", "Asura della corda")
    d.play()
    assert a in p.attack and b in p.attack
    d.check()


def test_vaso_di_amrita():
    d = Duel("Vaso di amrita", "h")
    c = d.c
    p = d.p
    a = d.put("a", None)
    d.play()
    c.cards[a].current_faith = 1
    c.destroy(a)
    assert a in p.attack and c.faith(a) == 12 and (c.total("Nettare") == 0)
    d.check()


def test_monte_mandara():
    d = Duel("Monte Mandara", "")
    c = d.c
    a = d.put("h", "Deva della corda")
    d.put("a", "Asura della riva occidentale")
    d.play(a)
    d.emit("on_turn_end")
    assert c.total("Nettare") == 5
    d.check()


def test_gemma_kaustubha():
    d = Duel("Gemma Kaustubha", "")
    c = d.c
    u = d.u
    a = d.put("a", "Deva della riva orientale")
    c.add(u, "Nettare", 4)
    assert c.force(a) == c.power(a) + 4
    d.check()


def test_oceano_di_latte():
    d = Duel("Oceano di latte", "")
    p = d.p
    d.put("a", "Deva della riva orientale")
    b = d.put("h", "Asura della riva occidentale")
    t = d.put("l", "Vasuki")
    d.play(b)
    assert t in p.attack
    d.check()


def test_tiro_della_corda():
    d = Duel("Tiro della corda", "")
    c = d.c
    p = d.p
    d.put("a", "Deva della riva orientale")
    d.put("a", "Asura della riva occidentale")
    d.put("r", None)
    d.play()
    assert c.total("Nettare") == 4 and len(p.hand) == 2
    d.check()


def test_patto_degli_avversari():
    d = Duel("Patto degli avversari", "")
    p = d.p
    d.put("a", "Deva della riva orientale")
    b = d.put("l", "Asura della corda")
    d.play()
    assert b in p.attack
    d.check()


def test_veleno_halahala():
    d = Duel("Veleno Halahala", "")
    p = d.p
    q = d.q
    d.play()
    assert q.sin == 18 and p.sin == 48
    d.check()


def test_vortice_del_mandara():
    d = Duel("Vortice del Mandara", "")
    c = d.c
    q = d.q
    a = d.put("r", None)
    b = d.put("R", None)
    t = d.put("B", None)
    d.put("a", "Vasuki")
    c.add(a, "Nettare", 2)
    d.play()
    assert b in q.graveyard and t in q.graveyard
    d.check()


def test_il_medico_degli_dei():
    d = Duel("Il medico degli dèi", "")
    c = d.c
    p = d.p
    a = d.put("r", None)
    b = d.put("a", None)
    t = d.put("l", "Dhanvantari")
    c.add(a, "Nettare", 4)
    d.play()
    assert c.faith(b) == 20 and t in p.attack
    d.check()


def test_inganno_di_mohini():
    d = Duel("Inganno di Mohini", "")
    c = d.c
    p = d.p
    a = d.put("r", None)
    d.put("a", "Mohini")
    t = d.put("A", None)
    c.add(a, "Nettare", 4)
    d.play()
    assert t in p.attack and c.force(t) == 6
    d.check()


def test_distribuzione_dellamrita():
    d = Duel("Distribuzione dell’amrita", "")
    c = d.c
    p = d.p
    a = d.put("r", None)
    b = d.put("l", "Vishnu")
    c.add(a, "Nettare", 8)
    d.play()
    assert b in p.attack and c.force(b) == c.power(b) + 5
    d.check()


def test_esploratore_vanara():
    d = Duel("Esploratore Vanara", "h")
    p = d.p
    d.put("l", "Portatore di pietre Vanara")
    d.put("l", "Angada, principe Vanara")
    d.play()
    assert len(p.hand) == 2
    d.check()


def test_portatore_di_pietre_vanara():
    d = Duel("Portatore di pietre Vanara", "d")
    p = d.p
    d.put("a", None)
    b = d.put("l", "Pietra del ponte")
    d.promote()
    assert b in p.artifacts
    d.check()


def test_arciere_di_ayodhya():
    d = Duel("Arciere di Ayodhya", "")
    c = d.c
    u = d.u
    d.put("d", "Portatore di pietre Vanara")
    assert c.force(u) == c.power(u) + 5
    d.check()


def test_nala_architetto_vanara():
    d = Duel("Nala, architetto Vanara", "h")
    p = d.p
    a = d.put("l", "Ponte verso Lanka")
    d.play()
    assert p.building == a
    d.check()


def test_angada_principe_vanara():
    d = Duel("Angada, principe Vanara", "d")
    q = d.q
    d.put("a", None)
    d.put("b", "Ponte verso Lanka")
    t = d.put("R", None)
    d.promote()
    assert q.sin == 22 and t in q.graveyard
    d.check()


def test_jambavan():
    d = Duel("Jambavan", "")
    c = d.c
    p = d.p
    a = d.put("d", "Portatore di pietre Vanara")
    d.activate()
    assert a in p.attack and c.faith(a) == c.base(a) + 4
    d.check()


def test_lakshmana():
    d = Duel("Lakshmana", "d")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("a", "Rama")
    c.destroy(a)
    assert a in p.attack and u in p.graveyard
    d.check()


def test_sita():
    d = Duel("Sita", "h")
    p = d.p
    a = d.put("l", "Rama")
    d.play()
    assert a in p.hand
    d.check()


def test_sugriva_re_vanara():
    d = Duel("Sugriva, re Vanara", "h")
    p = d.p
    d.put("a", None)
    b = d.put("l", "Portatore di pietre Vanara")
    t = d.put("l", "Angada, principe Vanara")
    d.play()
    assert b in p.defense and t in p.defense
    d.check()


def test_hanuman_eroe_vanara():
    d = Duel("Hanuman, eroe Vanara", "d")
    p = d.p
    q = d.q
    d.put("a", None)
    b = d.put("R", None)
    t = d.put("l", "Sita")
    d.promote()
    assert t in p.attack and b in q.excommunicated
    d.check()


def test_rama():
    d = Duel("Rama", "")
    c = d.c
    e = d.e
    u = d.u
    d.put("a", "Sita")
    b = d.put("A", None)
    t = d.put("A", None)
    d.hit(u, b)
    assert c.faith(t) == 5 and dispatch(e, "extra_attack", 0, False, card=u)
    d.check()


def test_pietra_del_ponte():
    d = Duel("Pietra del ponte", "")
    p = d.p
    d.put("b", "Ponte verso Lanka")
    d.activate()
    assert len(p.hand) == 2 and p.temporary_inspiration == 3
    d.check()


def test_anello_di_rama():
    d = Duel("Anello di Rama", "")
    p = d.p
    d.put("a", None)
    b = d.put("l", "Hanuman, eroe Vanara")
    d.activate()
    assert b in p.defense
    d.check()


def test_arco_di_rama():
    d = Duel("Arco di Rama", "")
    c = d.c
    a = d.put("a", "Rama")
    assert c.force(a) == c.power(a) + 7
    d.check()


def test_ponte_verso_lanka():
    d = Duel("Ponte verso Lanka", "")
    c = d.c
    p = d.p
    u = d.u
    d.put("a", None)
    b = d.put("d", "Portatore di pietre Vanara")
    d.activate()
    assert b in p.attack and c.counters(u, "Ponte") == 1
    d.check()


def test_consiglio_di_jambavan():
    d = Duel("Consiglio di Jambavan", "")
    p = d.p
    d.put("b", "Ponte verso Lanka")
    b = d.put("l", "Portatore di pietre Vanara")
    d.play()
    assert b in p.hand and p.temporary_inspiration == 4
    d.check()


def test_balzo_sulloceano():
    d = Duel("Balzo sull’oceano", "")
    p = d.p
    d.put("a", None)
    b = d.put("h", "Angada, principe Vanara")
    d.play()
    assert b in p.attack
    d.check()


def test_incendio_di_lanka():
    d = Duel("Incendio di Lanka", "")
    c = d.c
    q = d.q
    a = d.put("a", None)
    b = d.put("d", "Hanuman, eroe Vanara")
    d.put("A", None)
    t = d.put("R", None)
    v = d.put("B", None)
    c.swap(a, b)
    d.play()
    assert t in q.graveyard and v in q.graveyard
    d.check()


def test_erba_sanjivani():
    d = Duel("Erba Sanjivani", "")
    c = d.c
    p = d.p
    a = d.put("a", "Hanuman, eroe Vanara")
    b = d.put("l", "Lakshmana")
    d.play()
    assert b in p.attack and c.faith(a) == c.base(a) + 6
    d.check()


def test_freccia_infallibile():
    d = Duel("Freccia infallibile", "")
    q = d.q
    d.put("a", "Rama")
    b = d.put("A", None)
    d.play()
    assert b in q.excommunicated and q.sin == 17
    d.check()


def test_ritorno_ad_ayodhya():
    d = Duel("Ritorno ad Ayodhya", "")
    p = d.p
    d.put("a", "Rama")
    d.put("a", "Sita")
    t = d.put("l", "Lakshmana")
    v = d.put("l", "Arco di Rama")
    d.play()
    assert t in p.attack and v in p.artifacts and (p.sin == 30)
    d.check()


def test_assedio_di_lanka():
    d = Duel("Assedio di Lanka", "")
    c = d.c
    q = d.q
    d.put("b", "Ponte verso Lanka")
    b = d.put("a", "Angada, principe Vanara")
    d.put("g", "Portatore di pietre Vanara")
    v = d.put("R", None)
    d.put("R", None)
    d.play()
    assert c.force(b) == c.power(b) + 4 and v in q.graveyard
    d.check()


def test_scudiero_di_indraprastha():
    d = Duel("Scudiero di Indraprastha", "")
    c = d.c
    p = d.p
    u = d.u
    a = d.put("l", "Nakula, fratello Pandava")
    c.send(u)
    assert a in p.graveyard and len(p.hand) == 1
    d.check()


def test_araldo_dei_pandava():
    d = Duel("Araldo dei Pandava", "h")
    p = d.p
    a = d.put("l", "Nakula, fratello Pandava")
    d.play()
    assert a in p.hand
    d.check()


def test_nakula_fratello_pandava():
    d = Duel("Nakula, fratello Pandava", "h")
    p = d.p
    d.put("a", "Bhima, fratello Pandava")
    b = d.put("l", "Sahadeva, fratello Pandava")
    d.play()
    assert b in p.attack and len(p.hand) == 2
    d.check()


def test_sahadeva_fratello_pandava():
    d = Duel("Sahadeva, fratello Pandava", "h")
    p = d.p
    d.put("a", "Nakula, fratello Pandava")
    b = d.put("l", "Arjuna, fratello Pandava")
    d.put("l", None)
    d.put("l", None)
    d.play()
    assert b in p.graveyard and len(p.hand) == 2
    d.check()


def test_abhimanyu():
    d = Duel("Abhimanyu", "")
    p = d.p
    u = d.u
    a = d.put("A", None)
    b = d.put("A", None)
    d.hit(u, a)
    d.hit(u, b)
    d.emit("on_turn_end")
    assert u in p.graveyard
    d.check()


def test_kunti():
    d = Duel("Kunti", "")
    p = d.p
    d.put("a", "Nakula, fratello Pandava")
    d.put("a", "Sahadeva, fratello Pandava")
    t = d.put("g", "Bhima, fratello Pandava")
    d.activate()
    assert t in p.defense
    d.check()


def test_draupadi():
    d = Duel("Draupadi", "")
    c = d.c
    p = d.p
    a = d.put("h", "Bhima, fratello Pandava")
    c.send(a)
    assert a in p.attack and len(p.hand) == 1
    d.check()


def test_yudhishthira_fratello_pandava():
    d = Duel("Yudhishthira, fratello Pandava", "")
    p = d.p
    d.put("g", "Nakula, fratello Pandava")
    d.put("g", "Bhima, fratello Pandava")
    d.emit("on_turn_end")
    assert p.sin == 31 and len(p.hand) == 2
    d.check()


def test_bhima_fratello_pandava():
    d = Duel("Bhima, fratello Pandava", "")
    c = d.c
    u = d.u
    d.put("g", "Nakula, fratello Pandava")
    d.put("g", "Sahadeva, fratello Pandava")
    assert c.force(u) == c.power(u) + 6
    d.check()


def test_arjuna_fratello_pandava():
    d = Duel("Arjuna, fratello Pandava", "")
    c = d.c
    u = d.u
    d.put("g", "Nakula, fratello Pandava")
    b = d.put("A", None)
    t = d.put("A", None)
    d.hit(u, b)
    assert c.faith(t) == 6
    d.check()


def test_krishna_auriga_di_arjuna():
    d = Duel("Krishna, auriga di Arjuna", "h")
    p = d.p
    a = d.put("g", "Arjuna, fratello Pandava")
    d.play()
    assert a in p.attack
    d.check()


def test_dadi_di_shakuni():
    d = Duel("Dadi di Shakuni", "")
    p = d.p
    a = d.put("h", "Cura")
    d.activate()
    assert len(p.hand) == 3 and a in p.graveyard
    d.check()


def test_mazza_di_bhima():
    d = Duel("Mazza di Bhima", "")
    c = d.c
    q = d.q
    a = d.put("a", "Bhima, fratello Pandava")
    d.hit(a)
    assert q.sin == 10 + c.power(a) + 8
    d.check()


def test_gandiva():
    d = Duel("Gandiva", "")
    c = d.c
    q = d.q
    a = d.put("a", "Arjuna, fratello Pandava")
    d.hit(a)
    d.hit(a)
    assert q.sin == 10 + 2 * (c.power(a) + 6)
    d.check()


def test_palazzo_di_indraprastha():
    d = Duel("Palazzo di Indraprastha", "")
    c = d.c
    a = d.put("a", "Nakula, fratello Pandava")
    d.put("a", "Sahadeva, fratello Pandava")
    d.put("g", "Bhima, fratello Pandava")
    d.emit("on_enter_field", a)
    assert c.force(a) == c.power(a) + 4 and c.faith(a) == c.base(a) + 4
    d.check()


def test_richiamo_della_conchiglia():
    d = Duel("Richiamo della conchiglia", "")
    p = d.p
    d.put("a", "Nakula, fratello Pandava")
    b = d.put("l", "Sahadeva, fratello Pandava")
    d.play()
    assert len(p.hand) == 2 and b in p.hand
    d.check()


def test_anni_di_esilio():
    d = Duel("Anni di esilio", "")
    p = d.p
    a = d.put("h", "Bhima, fratello Pandava")
    b = d.put("l", "Nakula, fratello Pandava")
    d.put("l", None)
    d.put("l", None)
    d.put("l", None)
    d.play()
    assert a in p.graveyard and b in p.graveyard and (len(p.hand) == 3)
    d.check()


def test_partita_a_dadi():
    d = Duel("Partita a dadi", "")
    p = d.p
    q = d.q
    d.put("h", "Bhima, fratello Pandava")
    b = d.put("H", None)
    d.play()
    assert q.sin == 16 and b in q.graveyard and (len(p.hand) == 2)
    d.check()


def test_formazione_a_ruota():
    d = Duel("Formazione a ruota", "")
    c = d.c
    d.put("a", "Abhimanyu")
    d.put("g", "Bhima, fratello Pandava")
    t = d.put("A", None)
    v = d.put("A", None)
    d.play()
    assert c.faith(t) == 9 and c.faith(v) == 9
    d.check()


def test_consiglio_sul_carro():
    d = Duel("Consiglio sul carro", "")
    p = d.p
    d.put("a", "Krishna, auriga di Arjuna")
    d.put("a", "Arjuna, fratello Pandava")
    t = d.put("l", "Gandiva")
    d.play()
    assert t in p.artifacts
    d.check()


def test_duello_delle_mazze():
    d = Duel("Duello delle mazze", "")
    c = d.c
    q = d.q
    a = d.put("a", "Bhima, fratello Pandava")
    d.put("A", None)
    d.play()
    assert c.faith(a) == c.base(a) and q.sin == 10 + c.power(a)
    d.check()


def test_giuramento_requires_space_and_distinct_names():
    d = Duel("Giuramento dei cinque fratelli")
    d.put("A")
    for name in ("Nakula", "Sahadeva", "Bhima", "Arjuna", "Arjuna"):
        d.put("g", f"{name}, fratello Pandava")
    assert not runtime_cards.can_play(d.e, 0, d.u)[0]
    d.put("g", "Yudhishthira, fratello Pandava")
    assert runtime_cards.can_play(d.e, 0, d.u)[0]
    for zone in "aaaddd":
        d.put(zone)
    assert not runtime_cards.can_play(d.e, 0, d.u)[0]


def test_giuramento_dei_cinque_fratelli():
    d = Duel("Giuramento dei cinque fratelli", "")
    c = d.c
    q = d.q
    d.put("a", "Nakula, fratello Pandava")
    d.put("a", "Sahadeva, fratello Pandava")
    d.put("g", "Yudhishthira, fratello Pandava")
    d.put("g", "Bhima, fratello Pandava")
    d.put("g", "Arjuna, fratello Pandava")
    z = d.put("A", None)
    d.play()
    assert c.count("s") == 4 and z in q.excommunicated
    d.check()


def test_ganesha():
    d = Duel("Ganesha", "h")
    q = d.q
    a = d.put("R", None)
    d.play()
    assert a in q.graveyard
    d.check()


def test_sarasvati():
    d = Duel("Sarasvati", "")
    c = d.c
    p = d.p
    a = d.put("g", "Richiamo della conchiglia")
    b = d.put("h", "Cura")
    c.send(b)
    assert a in p.hand
    d.check()


def test_offerta_di_fiori_di_loto():
    d = Duel("Offerta di fiori di loto", "")
    c = d.c
    p = d.p
    a = d.put("a", "Nakula, fratello Pandava")
    d.put("a", "Sahadeva, fratello Pandava")
    d.put("a", "Bhima, fratello Pandava")
    d.play()
    assert len(p.hand) == 2 and c.faith(a) == c.base(a) + 5
    d.check()


def test_durga_signora_del_leone():
    d = Duel("Durga, signora del leone", "h")
    q = d.q
    a = d.put("R", None)
    d.play()
    assert a in q.graveyard
    d.check()


def test_sostentamento_divino():
    d = Duel("Sostentamento divino", "")
    c = d.c
    p = d.p
    a = d.put("r", None)
    b = d.put("h", "Bhima, fratello Pandava")
    p.inspiration = 10
    d.emit("on_turn_start")
    assert p.inspiration == 6
    c.add(a, "Nettare", 2)
    d.play(b)
    assert p.inspiration == 5 and (not c.total("Nettare"))
    d.check()


def test_sete_d_immortalita():
    d = Duel("Sete d'immortalità", "")
    c = d.c
    p = d.p
    d.put("r", None)
    b = d.put("a", None)
    d.hit(b)
    d.emit("on_turn_end")
    assert p.sin == 46 and c.total("Nettare") == 6
    d.check()


def test_il_prezzo_dell_immortalita():
    d = Duel("Il prezzo dell'immortalità", "")
    c = d.c
    p = d.p
    a = d.put("r", None)
    c.add(a, "Nettare", 5)
    c.spend("Nettare", 2)
    c.destroy(a)
    assert p.sin == 45
    d.check()


def test_combo_palla_ripresa_e_rigiocata():
    d = Duel("Palla di caucciù")
    d.put("b", "Campo del gioco della palla")
    saint = d.put("a")
    d.play()
    d.activate()
    d.play()
    assert d.p.sin == 36 and d.c.force(saint) == 10
    assert not runtime_cards.can_activate(d.e, 0, d.u)[0]
    d.check()


def test_combo_seme_persefone_ade():
    d = Duel("Seme di melagrana")
    d.put("a", "Ade")
    hero = d.put("l", "Persefone")
    d.put("A")
    d.put("R")
    d.activate()
    assert hero in d.p.attack
    assert d.e.activate_ability(0, "a1").ok
    assert hero in d.p.graveyard and d.u in d.p.artifacts
    assert len(d.q.graveyard) == 2 and d.q.sin >= 20
    d.check()


def test_combo_argo_gemelli():
    d = Duel("Argo, nave parlante")
    a = d.put("a", "Polluce di Argo")
    b = d.put("d", "Castore di Argo")
    t = d.put("l", "Tifi, timoniere di Argo")
    d.activate()
    assert b in d.p.attack and a in d.p.defense and t in d.p.hand
    d.check()


def test_combo_filo_teseo_minotauro():
    d = Duel("Filo di Arianna")
    hero = d.put("a", "Teseo")
    beast = d.put("A", "Minotauro del Labirinto")
    d.activate()
    d.play(hero)
    assert beast in d.q.graveyard and len(d.p.hand) == 2
    d.check()


def test_combo_uzume_grotta_amaterasu():
    d = Duel("Ame no Uzume")
    d.put("i", "Danza degli spiriti")
    cave = d.put("g", "Grotta celeste")
    d.put("g", "Kagura dei passi lievi")
    for name in ("Kagura del ventaglio", "Kagura delle campane"):
        d.play(d.put("h", name))
    d.activate()
    assert d.p.building == cave
    sun = d.put("l", "Amaterasu")
    assert d.e.activate_ability(0, "b").ok
    assert sun in d.p.attack and len(d.p.excommunicated) == 3
    d.check()


def test_combo_mura_gilgamesh():
    d = Duel("Mura di Uruk")
    king = d.put("a", "Gilgamesh")
    friend = d.put("h", "Enkidu")
    d.e.choose_summon_slot = lambda side, uid, slots: "d1"
    d.activate()
    assert friend in d.p.defense and d.c.force(king) == d.c.power(king) + 6
    d.check()


def test_combo_abzu_diluvio():
    d = Duel("Barca del diluvio")
    victim = d.put("A")
    assert not runtime_cards.can_activate(d.e, 0, d.u)[0]
    d.play(d.put("h", "Vaso dell’Abzu"))
    d.activate()
    assert victim in d.q.excommunicated and d.c.total("Acqua") == 0
    d.check()


def test_combo_vasuki_vishnu():
    d = Duel("Vasuki")
    d.put("a", "Deva della riva orientale")
    d.put("d", "Asura della riva occidentale")
    d.put("r")
    god = d.put("a", "Vishnu")
    d.put("A")
    d.put("R")
    assert not runtime_cards.can_activate(d.e, 0, god)[0]
    d.activate()
    assert d.e.activate_ability(0, "a3").ok
    assert len(d.q.excommunicated) == 2 and not d.c.total("Nettare")
    d.check()


def test_combo_ponte_portatore():
    d = Duel("Ponte verso Lanka")
    d.put("a")
    d.put("d", "Portatore di pietre Vanara")
    stone = d.put("l", "Pietra del ponte")
    d.activate()
    assert stone in d.p.artifacts and d.c.counters(d.u, "Ponte") >= 1
    d.check()


def test_scomunica_bloccata_non_rimuove_unut():
    d = Duel("Vishnu")
    for zone in ("A", "G", "H", "L"):
        card = d.put(zone, "Unut")
        assert not d.c.ban(card)
        assert card in d.c.pool(zone)
    d.check()


def test_reazioni_fuori_finestra():
    for name in (
        "Tregua armata",
        "Casa dei pipistrelli",
        "Conto in sospeso",
        "Ripiegamento",
        "Sale sulla soglia",
        "Rimbalzo contro il muro",
        "Gomito del corridoio",
        "Pietra all’ingresso di Yomi",
    ):
        d = Duel(name)
        assert not runtime_cards.can_play(d.e, 0, d.u)[0], name
        assert d.u in d.p.hand


def test_albero_sacro_pescato_con_concentrazione():
    d = Duel("Concentrazione", "h")
    tree = d.put("l", "Albero Sacro")
    d.play()
    assert d.e.state.active_player == 1
    assert tree in d.p.attack and not d.p.hand
    assert d.c.count("s", "Token Albero") == 1
    assert not d.e.state.flags.get("_runtime_waiting_for_reveal")
    d.e.end_turn()
    assert d.c.count("s", "Token Albero") == 2
    d.check()


def test_albero_sacro_preparazione_senza_token_extra():
    d = Duel("Albero Sacro", "l")
    state = d.e.state
    state.turn_number = state.preparation_turns_done = 0
    state.phase = "preparation"
    d.e.initial_setup_draw()
    d.e.start_turn()
    assert state.active_player == 1 and state.preparation_turns_done == 1
    assert d.u in d.p.attack and not d.c.has("Token Albero", "s")
    d.e.start_turn()
    d.e.end_turn()
    assert state.preparation_turns_done == 2
    assert not d.c.has("Token Albero", "s")
    d.check()


def test_albero_sacro_fede_per_ogni_sconfitta():
    d = Duel("Albero Sacro")
    d.e.destroy_saint_by_uid(0, d.put("a", "Token Albero"), cause="effect")
    d.e.destroy_saint_by_uid(1, d.put("A", "Token Albero"), cause="battle")
    assert d.c.faith(d.u) == 10
    d.e.destroy_saint_by_uid(0, d.put("a", "Token Albero"), cause="battle")
    assert d.c.faith(d.u) == 12
    d.put("b", "Ruscello Sacro")
    for expected in (16, 20):
        d.e.destroy_saint_by_uid(0, d.put("a", "Token Albero"), cause="battle")
        assert d.c.faith(d.u) == expected
    assert d.p.sin == 40
    d.check()


def test_albero_sacro_campo_pieno():
    d = Duel("Albero Sacro")
    for zone in "aaddd":
        d.put(zone)
    d.e.end_turn()
    assert not d.c.has("Token Albero", "s")
    assert not d.e.state.flags.get("_runtime_waiting_for_reveal")
    d.check()


def test_albero_sacro_pescato_nel_turno_avversario():
    d = Duel("Albero Sacro", "l")
    d.e.state.active_player = 1
    d.e.draw_cards(0, 1)
    assert d.u in d.p.attack and d.e.state.active_player == 1
    d.e.end_turn()
    d.e.start_turn()
    assert d.e.state.active_player == 0 and d.c.count("s", "Token Albero") == 1
    d.check()
