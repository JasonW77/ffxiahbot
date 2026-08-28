---
name: ffxiahbot-dev
description: Develop, test, and run ffxiahbot. Use when changing broker/buyer/seller, scrubbing ffxiah.com, SQLAlchemy tables, or running uv/pytest.
---

# ffxiahbot

Read `docs/setup.md` and `docs/usage.md`.

```
uv run ffxiahbot --help
uv run ffxiahbot broker
uv run pytest
```

Apps: `broker` (buy/sell loop), `clear`, `refill`, `scrub` (ffxiah.com prices).

- Global flags (`--verbose`) before the subcommand.
- `stock_unlocked_only` uses `ahbot_unlocked_items` (list-to-unlock, stock forever).
- Category stock caps: gear/scrolls random 1–5, furnishings 1–3, mats/consumables from CSV.
- Unlistable items (`NoAuction` / AH category none) are skipped.
- Table changes must match LSB `sql/` column types.
