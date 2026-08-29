from ffxiahbot.auction.unlocker import Unlocker
from ffxiahbot.database import Database
from ffxiahbot.tables.auctionhouse import AuctionHouse
from ffxiahbot.tables.char_inventory import CharInventory
from ffxiahbot.tables.delivery_box import DeliveryBox
from ffxiahbot.tables.item_basic import GIL_ITEM_ID, NO_AUCTION_FLAG, ItemBasic
from ffxiahbot.tables.unlocked import UnlockedItem


def test_refresh_unlocks_active_player_listings_only(populated_fake_db: Database) -> None:
    with populated_fake_db.scoped_session() as session:
        session.add(ItemBasic(itemid=10, flags=0, ah=33))
        session.add(ItemBasic(itemid=11, flags=0, ah=34))
        session.add(ItemBasic(itemid=12, flags=0, ah=35))
        session.add(ItemBasic(itemid=13, flags=NO_AUCTION_FLAG, ah=33))
        session.add(ItemBasic(itemid=14, flags=0, ah=0))
        session.add(CharInventory(charid=1, location=0, slot=0, itemid=GIL_ITEM_ID, quantity=500))
        session.add(CharInventory(charid=1, location=0, slot=1, itemid=10, quantity=2))
        session.add(CharInventory(charid=1, location=0, slot=2, itemid=13, quantity=1))
        session.add(CharInventory(charid=1, location=0, slot=3, itemid=14, quantity=1))
        session.add(DeliveryBox(charid=1, box=1, slot=0, itemid=11, quantity=1))
        session.add(
            AuctionHouse(
                itemid=12,
                stack=0,
                seller=1,
                seller_name="Player",
                date=1,
                price=100,
            )
        )
        session.add(
            AuctionHouse(
                itemid=99,
                stack=0,
                seller=0,
                seller_name="X",
                date=1,
                price=100,
            )
        )
        session.add(
            AuctionHouse(
                itemid=10,
                stack=0,
                seller=1,
                seller_name="Player",
                date=1,
                price=100,
                sale=100,
                sell_date=2,
                buyer_name="Buyer",
            )
        )

    unlocker = Unlocker(db=populated_fake_db, rollback=True, fail=True, seller=0)
    unlocked = unlocker.refresh()
    assert unlocked == {12}

    unlocked_again = unlocker.refresh()
    assert unlocked_again == {12}
    with populated_fake_db.scoped_session() as session:
        assert session.query(UnlockedItem).count() == 1


def test_refresh_keeps_unlocks_after_listing_removed(populated_fake_db: Database) -> None:
    with populated_fake_db.scoped_session() as session:
        session.add(ItemBasic(itemid=10, flags=0, ah=33))
        session.add(
            AuctionHouse(
                itemid=10,
                stack=0,
                seller=1,
                seller_name="Player",
                date=1,
                price=100,
            )
        )

    unlocker = Unlocker(db=populated_fake_db, rollback=True, fail=True, seller=0)
    assert unlocker.refresh() == {10}

    with populated_fake_db.scoped_session() as session:
        session.query(AuctionHouse).delete()

    assert unlocker.refresh() == {10}


def test_note_listings_persists_auctionable_ids(populated_fake_db: Database) -> None:
    with populated_fake_db.scoped_session() as session:
        session.add(ItemBasic(itemid=10, flags=0, ah=33))
        session.add(ItemBasic(itemid=11, flags=NO_AUCTION_FLAG, ah=33))

    unlocker = Unlocker(db=populated_fake_db, rollback=True, fail=True, seller=0)
    newly = unlocker.note_listings({10, 11})
    assert newly == {10}
    assert unlocker.get_unlocked_itemids() == {10}
