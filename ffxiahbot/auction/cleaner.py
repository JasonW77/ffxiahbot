from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Query

from ffxiahbot.auction.worker import Worker
from ffxiahbot.logutils import capture, logger
from ffxiahbot.tables.auctionhouse import AuctionHouse


@dataclass(frozen=True)
class Cleaner(Worker):
    """
    Auction House cleaner.
    """

    def clear(self, seller: int | None = None) -> None:
        """
        Clear out auction house.

        Args:
            seller: The seller to clear out (if None, all rows are cleared).
        """
        # clear rows
        if seller is None:
            # perform query
            with self.scoped_session() as session:
                n = session.query(AuctionHouse).delete()
                logger.info("%d rows dropped", n)

        # clear rows of seller
        else:
            # validate seller
            with capture(fail=self.fail):
                if not isinstance(seller, int) or not seller >= 0:
                    raise RuntimeError("invalid seller: %s", seller)

                # perform query
                with self.scoped_session() as session:
                    n = (
                        session
                        .query(AuctionHouse)
                        .filter(
                            AuctionHouse.seller == seller,
                        )
                        .delete()
                    )
                    logger.info("%d rows dropped", n)

    def count(self, seller: int | None = None) -> int:
        """
        Count the number of rows that would be dropped.

        Args:
            seller: The seller to count (if None, all rows are counted).

        Returns:
            The number of rows.
        """
        # count rows
        if seller is None:
            # perform query
            with self.scoped_session() as session:
                n = session.query(AuctionHouse).count()
                return int(n)

        # count rows of seller
        else:
            # validate seller
            with capture(fail=self.fail):
                if not isinstance(seller, int) or not seller >= 0:
                    raise RuntimeError("invalid seller: %s", seller)

                # perform query
                with self.scoped_session() as session:
                    n = (
                        session
                        .query(AuctionHouse)
                        .filter(
                            AuctionHouse.seller == seller,
                        )
                        .count()
                    )
                    return int(n)

    def clear_locked_bot_stock(self, seller: int, seller_name: str, unlocked_itemids: set[int]) -> int:
        """
        Remove bot listings and fake history for items that have never been unlocked.

        Keeps player listings, real sales to players, and bot stock for unlocked items.

        Args:
            seller: The bot seller id.
            seller_name: The bot seller name (used to identify fake self-history).
            unlocked_itemids: Item ids the bot is allowed to stock.

        Returns:
            The number of rows deleted.
        """
        with self.scoped_session() as session:
            listings = session.query(AuctionHouse).filter(
                AuctionHouse.seller == seller,
                AuctionHouse.sale == 0,
            )
            listings = self._exclude_unlocked(listings, unlocked_itemids)
            n_listings = listings.delete(synchronize_session=False)

            fake_history = session.query(AuctionHouse).filter(
                AuctionHouse.seller == seller,
                AuctionHouse.sale != 0,
                AuctionHouse.buyer_name == seller_name,
            )
            fake_history = self._exclude_unlocked(fake_history, unlocked_itemids)
            n_history = fake_history.delete(synchronize_session=False)

            logger.info(
                "cleared %d locked bot listing(s) and %d fake history row(s)",
                n_listings,
                n_history,
            )
            return int(n_listings) + int(n_history)

    @staticmethod
    def _exclude_unlocked(query: Query[AuctionHouse], unlocked_itemids: set[int]) -> Query[AuctionHouse]:
        """
        Restrict a query to rows whose itemid is not in the unlocked set.
        """
        if unlocked_itemids:
            return query.filter(AuctionHouse.itemid.notin_(unlocked_itemids))
        return query
