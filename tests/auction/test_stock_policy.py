import random

import pytest

from ffxiahbot.auction.stock_policy import effective_stock


@pytest.mark.parametrize(
    ("ah", "stock", "expected_range"),
    [
        pytest.param(38, 20, (20, 20), id="smithing-mat"),
        pytest.param(33, 10, (10, 10), id="medicine"),
        pytest.param(15, 10, (10, 10), id="ammo"),
        pytest.param(3, 10, (1, 5), id="sword"),
        pytest.param(28, 10, (1, 5), id="white-magic-scroll"),
        pytest.param(34, 10, (1, 3), id="furnishing"),
        pytest.param(None, 10, (10, 10), id="unknown-category"),
        pytest.param(3, 0, (0, 0), id="zero-stock"),
    ],
)
def test_effective_stock(ah: int | None, stock: int, expected_range: tuple[int, int]) -> None:
    rng = random.Random(0)
    result = effective_stock(stock, ah, rng=rng)
    low, high = expected_range
    assert low <= result <= high
