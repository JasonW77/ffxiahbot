from sqlalchemy import text
from sqlalchemy.dialects.mysql import INTEGER, SMALLINT, TINYINT
from sqlalchemy.orm import Mapped, mapped_column

from ffxiahbot.tables.base import Base


class DeliveryBox(Base):
    """
    Subset of the server delivery_box table used to discover possessed items.
    """

    __tablename__ = "delivery_box"

    charid: Mapped[int] = mapped_column(INTEGER(10, unsigned=True), nullable=False, primary_key=True)
    box: Mapped[int] = mapped_column(TINYINT(1, unsigned=True), nullable=False, primary_key=True)
    slot: Mapped[int] = mapped_column(
        SMALLINT(3, unsigned=True), nullable=False, server_default=text("'0'"), primary_key=True
    )
    itemid: Mapped[int] = mapped_column(SMALLINT(5, unsigned=True), nullable=False)
    quantity: Mapped[int] = mapped_column(INTEGER(10, unsigned=True), nullable=False)
