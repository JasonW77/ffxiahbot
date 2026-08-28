from ffxiahbot.auction.level_filter import filter_itemids_by_max_level
from ffxiahbot.auction.unlocker import Unlocker
from ffxiahbot.tables.auctionhouse import AuctionHouse
from ffxiahbot.tables.item_basic import ItemBasic
from ffxiahbot.tables.item_equipment import ItemEquipment


def test_filter_itemids_by_max_level_drops_high_gear(populated_fake_db) -> None:
    with populated_fake_db.scoped_session() as session:
        session.add(ItemEquipment(itemid=100, level=75))
        session.add(ItemEquipment(itemid=101, level=99))
        session.add(ItemEquipment(itemid=102, level=80))
        session.commit()

        result = filter_itemids_by_max_level(session, {100, 101, 102, 200}, 75)
        assert result == {100, 200}


def test_refresh_skips_listings_above_max_item_level(populated_fake_db) -> None:
    with populated_fake_db.scoped_session() as session:
        session.add(ItemBasic(itemid=10, flags=0, ah=33))
        session.add(ItemBasic(itemid=11, flags=0, ah=33))
        session.add(ItemEquipment(itemid=10, level=75))
        session.add(ItemEquipment(itemid=11, level=99))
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
        session.add(
            AuctionHouse(
                itemid=11,
                stack=0,
                seller=1,
                seller_name="Player",
                date=1,
                price=100,
            )
        )

    unlocker = Unlocker(
        db=populated_fake_db,
        rollback=True,
        fail=True,
        seller=0,
        max_item_level=75,
    )
    assert unlocker.refresh() == {10}
