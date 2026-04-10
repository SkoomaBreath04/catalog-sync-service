# Catalog Sync Service
Syncs product catalogs between Zoho Inventory and external marketplaces.

## Architecture
```
┌────────────────┐     ┌──────────────┐     ┌────────────────┐
│ Zoho Inventory │◀───▶│  Sync Engine │◀───▶│  Marketplaces  │
└────────────────┘     └──────┬───────┘     └────────────────┘
                       ┌──────▼───────┐
                       │   Postgres   │
                       └──────────────┘
```

## Team
| Member | Area |
|--------|------|
| Frank  | Delta sync |
| Grace  | Bulk operations |
| Hiro   | Sync engine architecture |
