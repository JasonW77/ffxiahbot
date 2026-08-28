from sqlalchemy import text
from sqlalchemy.dialects.mysql import SMALLINT, TINYINT
from sqlalchemy.orm import Mapped, mapped_column

from ffxiahbot.tables.base import Base


class ItemEquipment(Base):
    """
    Subset of item_equipment used for Classic 75 AH / unlock level checks.
    """

    __tablename__ = "item_equipment"

    itemid: Mapped[int] = mapped_column(SMALLINT(5, unsigned=True), nullable=False, primary_key=True)
    level: Mapped[int] = mapped_column(TINYINT(3, unsigned=True), nullable=False, server_default=text("'0'"))
