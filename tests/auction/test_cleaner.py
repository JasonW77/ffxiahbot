import pytest

from ffxiahbot.auction.cleaner import Cleaner
from ffxiahbot.database import Database
from ffxiahbot.tables.auctionhouse import AuctionHouse
from tests.cookbook import RANDOMIZE as R
from tests.cookbook import AuctionHouseRowBuilder as AHR
from tests.cookbook import setup_ah_transactions


@pytest.fixture()
def transactions() -> tuple[AHR, ...]:
    return (
        *AHR.many(count=1, price=1, seller=1, seller_name="A", itemid=1, stack=1, buyer_name="X", sell_date=R, sale=R),
        *AHR.many(count=1, price=1, seller=2, seller_name="B", itemid=2, stack=1, buyer_name="X", sell_date=R, sale=R),
        *AHR.many(count=1, price=1, seller=1, seller_name="A", itemid=3, stack=1),
        *AHR.many(count=1, price=1, seller=2, seller_name="B", itemid=4, stack=1),
    )


def test_clear_all(populated_fake_db: Database, transactions: tuple[AHR, ...]) -> None:
    setup_ah_transactions(populated_fake_db, *transactions)
    # ensure database has 4 rows
    with populated_fake_db.scoped_session() as session:
        assert session.query(AuctionHouse).count() == 4

    # clear all rows
    cleaner = Cleaner(populated_fake_db, rollback=True, fail=True)
    cleaner.clear(seller=None)

    # ensure database has 0 rows
    with populated_fake_db.scoped_session() as session:
        assert session.query(AuctionHouse).count() == 0


def test_clear_for_seller(populated_fake_db: Database, transactions: tuple[AHR, ...]) -> None:
    setup_ah_transactions(populated_fake_db, *transactions)
    # ensure database has 4 rows
    with populated_fake_db.scoped_session() as session:
        assert session.query(AuctionHouse).count() == 4

    # clear rows for seller 1
    cleaner = Cleaner(populated_fake_db, rollback=True, fail=True)
    cleaner.clear(seller=1)

    # ensure database has 2 rows
    with populated_fake_db.scoped_session() as session:
        assert session.query(AuctionHouse).count() == 2
        assert session.query(AuctionHouse).filter(AuctionHouse.seller == 1).count() == 0
        assert session.query(AuctionHouse).filter(AuctionHouse.seller == 2).count() == 2


def test_clear_locked_bot_stock(populated_fake_db: Database) -> None:
    setup_ah_transactions(
        populated_fake_db,
        AHR(seller=0, seller_name="X", itemid=1, stack=0, sale=0, sell_date=None, buyer_name=None, price=100),
        AHR(seller=0, seller_name="X", itemid=2, stack=0, sale=0, sell_date=None, buyer_name=None, price=100),
        AHR(seller=0, seller_name="X", itemid=2, stack=0, sale=100, sell_date=R, buyer_name="X", price=100),
        AHR(seller=0, seller_name="X", itemid=2, stack=0, sale=100, sell_date=R, buyer_name="Player", price=100),
        AHR(seller=1, seller_name="A", itemid=2, stack=0, sale=0, sell_date=None, buyer_name=None, price=100),
    )
    cleaner = Cleaner(populated_fake_db, rollback=True, fail=True)
    deleted = cleaner.clear_locked_bot_stock(seller=0, seller_name="X", unlocked_itemids={1})
    assert deleted == 2

    with populated_fake_db.scoped_session() as session:
        rows = session.query(AuctionHouse).order_by(AuctionHouse.id).all()
        assert [(row.itemid, row.seller, row.sale, row.buyer_name) for row in rows] == [
            (1, 0, 0, None),
            (2, 0, 100, "Player"),
            (2, 1, 0, None),
        ]
