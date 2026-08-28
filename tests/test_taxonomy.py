"""One runnable check for the parts that can silently go wrong."""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from art_collector import card as card_mod          # noqa: E402
from art_collector import pack, prompt              # noqa: E402
from art_collector.taxonomy import (                # noqa: E402
    ELEMENTS,
    KHAC,
    RARITIES,
    REALMS,
    resistance,
    weakness,
)


def test_ngu_hanh_cycle_is_a_single_5_cycle():
    seen, e = set(), "kim"
    for _ in range(5):
        assert e not in seen, "khắc cycle repeats early"
        seen.add(e)
        e = KHAC[e]
    assert e == "kim" and seen == set(ELEMENTS)


def test_weakness_and_resistance_are_inverse_and_never_self():
    for e in ELEMENTS:
        assert KHAC[weakness(e)] == e
        assert resistance(e) == KHAC[e]
        assert weakness(e) != e and resistance(e) != e


def test_drop_rates_sum_to_one():
    assert round(sum(r.drop for r in RARITIES.values()), 6) == 1.0


def test_shipped_cards_load_and_stay_on_budget():
    cards = card_mod.load_all()
    assert cards, "no cards in cards/"
    for c in cards:
        assert not card_mod.validate(c), f"{c.id} off budget"
        assert c.realm in REALMS and c.element in ELEMENTS
        assert "no text" in prompt.build(c)


def test_pack_always_fills_even_when_a_tier_is_missing():
    only_common = [c for c in card_mod.load_all() if c.rarity == "normal"]
    pulls = pack.open_pack(only_common, 5, random.Random(1))
    assert len(pulls) == 5
