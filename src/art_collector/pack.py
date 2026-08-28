"""Booster pack: roll rarities, pick cards."""

import random

from . import card as card_mod
from .taxonomy import RARITIES

PACK_SIZE = 5


def roll(rng: random.Random = random) -> str:
    keys = list(RARITIES)
    return rng.choices(keys, weights=[RARITIES[k].drop for k in keys])[0]


def open_pack(pool: list, size: int = PACK_SIZE, rng: random.Random = random) -> list:
    """Draw `size` cards from `pool`, one rarity roll each.

    Falls back to the nearest available rarity when the pool has none of the
    rolled tier — a fresh collection should still open a pack.
    """
    by_rarity = {}
    for c in pool:
        by_rarity.setdefault(c.rarity, []).append(c)
    if not by_rarity:
        return []

    order = list(RARITIES)
    picks = []
    for _ in range(size):
        want = roll(rng)
        i = order.index(want)
        # walk down to commoner tiers, then up
        for k in order[i::-1] + order[i:]:
            if by_rarity.get(k):
                picks.append((k, rng.choice(by_rarity[k])))
                break
    return picks
