from sqlalchemy import text
from sqlalchemy.dialects.mysql import INTEGER, SMALLINT, TINYINT
from sqlalchemy.orm import Mapped, mapped_column

from ffxiahbot.tables.base import Base

# Mirrors AirSkyBoat sql/item_basic.sql
NO_AUCTION_FLAG = 64
AH_CATEGORY_NONE = 0
GIL_ITEM_ID = 65535


class ItemBasic(Base):
    """
    Subset of the server item_basic table used to decide if an item can appear on the AH.
    """

    __tablename__ = "item_basic"

    itemid: Mapped[int] = mapped_column(SMALLINT(5, unsigned=True), nullable=False, primary_key=True)
    flags: Mapped[int] = mapped_column(INTEGER(10, unsigned=True), nullable=False, server_default=text("'0'"))
    ah: Mapped[int] = mapped_column("aH", TINYINT(2, unsigned=True), nullable=False, server_default=text("'99'"))
