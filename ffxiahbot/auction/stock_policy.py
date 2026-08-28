"""
AH category stock caps for broker restock (Classic 75 / low-pop realism).
"""

from __future__ import annotations

import random

# item_basic.aH categories — see AirSkyBoat sql/item_basic.sql
_SCROLL_CATEGORIES = frozenset({28, 29, 30, 31, 32, 45, 60})
_GEAR_CATEGORIES = frozenset(range(1, 15)) | frozenset(range(16, 27)) | {62}
_FURNISHING_CATEGORIES = frozenset({34})


def effective_stock(stock: int, ah_category: int | None, *, rng: random.Random | None = None) -> int:
    """
    Return the target listing count for a restock pass.

    Materials, consumables, ammo, and ninja tools use the CSV stock unchanged.
    Gear and scrolls use a random 1–5 cap. Furnishings use random 1–3.
    """
    if stock <= 0:
        return 0

    if ah_category is None:
        return stock

    roll = rng.randint if rng is not None else random.randint

    if ah_category in _SCROLL_CATEGORIES or ah_category in _GEAR_CATEGORIES:
        return roll(1, 5)

    if ah_category in _FURNISHING_CATEGORIES:
        return roll(1, 3)

    return stock
