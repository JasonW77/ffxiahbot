from __future__ import annotations

import datetime
from dataclasses import dataclass

from ffxiahbot import timeutils
from ffxiahbot.auction.worker import Worker
from ffxiahbot.logutils import logger
from ffxiahbot.tables.auctionhouse import AuctionHouse
from ffxiahbot.tables.char_inventory import CharInventory
from ffxiahbot.tables.delivery_box import DeliveryBox
from ffxiahbot.tables.item_basic import AH_CATEGORY_NONE, GIL_ITEM_ID, NO_AUCTION_FLAG, ItemBasic
from ffxiahbot.tables.unlocked import UnlockedItem


@dataclass(frozen=True)
class Unlocker(Worker):
    """
    Track which items players have possessed so the bot only restocks those.
    """

    #: Auction house seller id used by the bot. Player rows use a different seller id.
    seller: int

    def ensure_table(self) -> None:
        """
        Create the unlock table if it does not already exist.
        """
        UnlockedItem.__table__.create(self.db.engine, checkfirst=True)

    def refresh(self) -> set[int]:
        """
        Discover possessed auctionable items, persist them, and return the full unlock set.
        """
        self.ensure_table()
        possessed = self.discover_possessed_itemids()
        auctionable = self.filter_auctionable(possessed)
        newly_unlocked = self.persist_unlocks(auctionable)
        unlocked = self.get_unlocked_itemids()
        logger.info(
            "unlocks: possessed=%d auctionable=%d newly_unlocked=%d total_unlocked=%d",
            len(possessed),
            len(auctionable),
            len(newly_unlocked),
            len(unlocked),
        )
        if newly_unlocked:
            logger.info("newly unlocked itemids: %s", ", ".join(str(i) for i in sorted(newly_unlocked)))
        return unlocked

    def discover_possessed_itemids(self) -> set[int]:
        """
        Item ids currently in player inventory, delivery box, or player AH rows.
        """
        itemids: set[int] = set()
        with self.scoped_session() as session:
            itemids.update(
                row[0]
                for row in session
                .query(CharInventory.itemid)
                .filter(
                    CharInventory.quantity > 0,
                    CharInventory.itemid != GIL_ITEM_ID,
                    CharInventory.itemid != 0,
                )
                .distinct()
            )
            itemids.update(
                row[0]
                for row in session
                .query(DeliveryBox.itemid)
                .filter(
                    DeliveryBox.quantity > 0,
                    DeliveryBox.itemid != GIL_ITEM_ID,
                    DeliveryBox.itemid != 0,
                )
                .distinct()
            )
            itemids.update(
                row[0]
                for row in session
                .query(AuctionHouse.itemid)
                .filter(
                    AuctionHouse.seller != self.seller,
                    AuctionHouse.itemid != 0,
                    AuctionHouse.itemid != GIL_ITEM_ID,
                )
                .distinct()
            )
        return itemids

    def filter_auctionable(self, itemids: set[int]) -> set[int]:
        """
        Keep ids that the game allows on the auction house.
        """
        if not itemids:
            return set()

        with self.scoped_session() as session:
            rows = (
                session
                .query(ItemBasic.itemid)
                .filter(
                    ItemBasic.itemid.in_(itemids),
                    ItemBasic.ah != AH_CATEGORY_NONE,
                    ItemBasic.flags.op("&")(NO_AUCTION_FLAG) == 0,
                )
                .all()
            )
            return {row[0] for row in rows}

    def persist_unlocks(self, itemids: set[int]) -> set[int]:
        """
        Remember item ids forever. Returns ids that were not already unlocked.
        """
        if not itemids:
            return set()

        now = timeutils.timestamp(datetime.datetime.now())
        with self.scoped_session() as session:
            existing = {row[0] for row in session.query(UnlockedItem.itemid).all()}
            newly_unlocked = itemids - existing
            for itemid in newly_unlocked:
                session.add(UnlockedItem(itemid=itemid, unlocked_at=now))
            return newly_unlocked

    def get_unlocked_itemids(self) -> set[int]:
        """
        All item ids that have been unlocked at least once.
        """
        with self.scoped_session() as session:
            return {row[0] for row in session.query(UnlockedItem.itemid).all()}
