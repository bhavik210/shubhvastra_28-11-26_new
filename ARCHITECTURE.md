# Shubhvastra Complete ERP — Architecture

## Runtime
- Streamlit application (`app.py`)
- ERP module layer (`erp_modules.py`)
- SQLAlchemy 2.x database access
- PostgreSQL 16 for VPS deployment
- Docker Compose for app/database lifecycle
- Caddy reverse proxy for HTTPS

## Existing business core (preserved)
`agents`, `parties`, `orders`, `order_items`, `order_item_sizes`,
`order_dispatches`, `order_size_cancellations`, `sku_master`, `users`.

## Additive ERP tables
- `erp_suppliers`
- `erp_inventory_txn`
- `erp_purchase_orders`
- `erp_purchase_items`
- `erp_production_orders`
- `erp_quotations`
- `erp_sales_invoices`
- `erp_party_payments`
- `erp_audit_log`

## Data rules
1. Existing core tables are not dropped or truncated.
2. New ERP tables are created with `CREATE TABLE IF NOT EXISTS`.
3. Inventory is a movement ledger; current stock is `SUM(qty_delta)` by SKU and size.
4. Purchase receiving posts a stock-in movement once.
5. Completed production posts ready quantity once and locks the work order against accidental duplicate posting.
6. Party payments are linked to invoices; outstanding is invoice total less recorded receipts.
7. Secrets and database files are excluded from the package.

## Recommended rollout
1. Take a full backup of the live PostgreSQL database.
2. Deploy to a staging VPS/domain and connect a restored copy of production DB.
3. Verify legacy row counts and permissions.
4. Test stock movement, PO receiving, production completion, invoice/payment flow.
5. Test backup and restore on a separate test database.
6. Obtain business sign-off, then switch production DNS.
