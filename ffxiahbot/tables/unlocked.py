from sqlalchemy import text
from sqlalchemy.dialects.mysql import INTEGER, SMALLINT
from sqlalchemy.orm import Mapped, mapped_column

from ffxiahbot.tables.base import Base


class UnlockedItem(Base):
    """
    Items the AH bot is allowed to restock because a player has possessed them.
    """

    __tablename__ = "ahbot_unlocked_items"

    itemid: Mapped[int] = mapped_column(SMALLINT(5, unsigned=True), nullable=False, primary_key=True)
    unlocked_at: Mapped[int] = mapped_column(INTEGER(10, unsigned=True), nullable=False, server_default=text("'0'"))
