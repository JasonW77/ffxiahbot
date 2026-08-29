from __future__ import annotations

import datetime
from dataclasses import dataclass

from ffxiahbot import timeutils
from ffxiahbot.auction.level_filter import filter_itemids_by_max_level
from ffxiahbot.auction.worker import Worker
from ffxiahbot.logutils import logger
from ffxiahbot.tables.auctionhouse import AuctionHouse
from ffxiahbot.tables.item_basic import AH_CATEGORY_NONE, GIL_ITEM_ID, NO_AUCTION_FLAG, ItemBasic
from ffxiahbot.tables.unlocked import UnlockedItem


@dataclass(frozen=True)
class Unlocker(Worker):
    """
    Track which items players have listed on the AH so the bot only restocks those.

    Unlocks persist in ahbot_unlocked_items after the listing is removed.
    """

    #: Auction house seller id used by the bot. Player rows use a different seller id.
    seller: int
    #: Skip gear above this item_equipment.level (None = no level filter).
    max_item_level: int | None = None

    def ensure_table(self) -> None:
        """
        Create the unlock table if it does not already exist.
        """
        UnlockedItem.__table__.create(self.db.engine, checkfirst=True)

    def refresh(self) -> set[int]:
        """
        Discover active player AH listings, persist new unlocks, and return the full unlock set.
        """
        self.ensure_table()
        listed = self.discover_active_player_listings()
        auctionable = self.filter_auctionable(listed)
        auctionable = self.filter_by_max_level(auctionable)
        newly_unlocked = self.persist_unlocks(auctionable)
        unlocked = self.filter_by_max_level(self.get_unlocked_itemids())
        logger.info(
            "unlocks: listed=%d auctionable=%d newly_unlocked=%d total_unlocked=%d",
            len(listed),
            len(auctionable),
            len(newly_unlocked),
            len(unlocked),
        )
        if newly_unlocked:
            logger.info("newly unlocked itemids: %s", ", ".join(str(i) for i in sorted(newly_unlocked)))
        return unlocked

    def discover_active_player_listings(self) -> set[int]:
        """
        Item ids on active player auction house listings (not bot, not sold history rows).
        """
        with self.scoped_session() as session:
            rows = (
                session
                .query(AuctionHouse.itemid)
                .filter(
                    AuctionHouse.seller != self.seller,
                    AuctionHouse.seller != 0,
                    AuctionHouse.sale == 0,
                    AuctionHouse.sell_date == 0,
                    AuctionHouse.itemid != GIL_ITEM_ID,
                    AuctionHouse.itemid != 0,
                )
                .distinct()
                .all()
            )
            return {row[0] for row in rows}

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

    def filter_by_max_level(self, itemids: set[int]) -> set[int]:
        """
        Drop gear above max_item_level.
        """
        if self.max_item_level is None or not itemids:
            return itemids

        with self.scoped_session() as session:
            return filter_itemids_by_max_level(session, itemids, self.max_item_level)

    def note_listings(self, itemids: set[int]) -> set[int]:
        """
        Persist unlocks for player-listed item ids (e.g. before the buy loop consumes them).

        Returns item ids that were not already unlocked.
        """
        if not itemids:
            return set()

        auctionable = self.filter_auctionable(itemids)
        auctionable = self.filter_by_max_level(auctionable)
        newly_unlocked = self.persist_unlocks(auctionable)
        if newly_unlocked:
            logger.info(
                "noted player listings: input=%d auctionable=%d newly_unlocked=%d",
                len(itemids),
                len(auctionable),
                len(newly_unlocked),
            )
            logger.info("newly unlocked itemids: %s", ", ".join(str(i) for i in sorted(newly_unlocked)))
        return newly_unlocked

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
