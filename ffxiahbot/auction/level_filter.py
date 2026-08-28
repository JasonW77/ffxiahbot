from __future__ import annotations

from sqlalchemy.orm import Session

from ffxiahbot.tables.item_equipment import ItemEquipment


def filter_itemids_by_max_level(session: Session, itemids: set[int], max_level: int) -> set[int]:
    """
    Drop gear with item_equipment.level above max_level.

    Items with no equipment row (consumables, materials, etc.) are kept.
    """
    if not itemids:
        return set()

    rows = (
        session
        .query(ItemEquipment.itemid, ItemEquipment.level)
        .filter(ItemEquipment.itemid.in_(itemids))
        .all()
    )
    over_level = {row[0] for row in rows if row[1] > max_level}
    return itemids - over_level
