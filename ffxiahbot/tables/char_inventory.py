from sqlalchemy import text
from sqlalchemy.dialects.mysql import INTEGER, SMALLINT, TINYINT
from sqlalchemy.orm import Mapped, mapped_column

from ffxiahbot.tables.base import Base


class CharInventory(Base):
    """
    Subset of the server char_inventory table used to discover possessed items.
    """

    __tablename__ = "char_inventory"

    charid: Mapped[int] = mapped_column(INTEGER(10, unsigned=True), nullable=False, primary_key=True)
    location: Mapped[int] = mapped_column(
        TINYINT(1, unsigned=True), nullable=False, server_default=text("'0'"), primary_key=True
    )
    slot: Mapped[int] = mapped_column(
        TINYINT(2, unsigned=True), nullable=False, server_default=text("'0'"), primary_key=True
    )
    itemid: Mapped[int] = mapped_column(
        "itemId", SMALLINT(5, unsigned=True), nullable=False, server_default=text("'65535'")
    )
    quantity: Mapped[int] = mapped_column(INTEGER(10, unsigned=True), nullable=False, server_default=text("'0'"))
