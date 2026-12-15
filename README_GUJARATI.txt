SHUBHVASTRA COMPLETE POSTGRESQL APP FIX

Fixes:
- Normalizes PostgreSQL lowercase result aliases (Dispatched, Rate, Discount, Qty, Amount, Size, etc.) to the exact names expected by existing pandas/report code.
- Order List safely reads ID/id.
- Adds idempotent indexes on common join/filter columns for report performance.
- Keeps restore safety: no unsafe parent-ID fallback; missing parent rows are not attached to another order.
- Includes existing logos and Streamlit config.

DEPLOY:
1. Take a fresh PostgreSQL backup.
2. Extract ZIP and replace app.py in the GitHub repo.
3. Keep the included static folder and .streamlit config; keep other project assets.
4. If your current requirements.txt has extra dependencies, preserve them.
5. Commit to the Render-connected branch and wait until deployment is Live.

The original uploaded .db was not modified. No live database records are deleted by these code changes. Python syntax compilation passed, but live Render/PostgreSQL end-to-end testing was not possible here. Performance also depends on database network latency, Render resources and data volume.


UPDATE v2: Fixed PostgreSQL case-sensitive alias for Details in _pending_raw() by quoting SQL alias as "Details". Also quoted Rate and Dispatched aliases consistently. Python syntax compilation passed.


Dashboard Rate Fix:
- Normalizes query result column names locally in dashboard performance calculation.
- Prevents KeyError: 'rate' caused by the global report alias normalizer.
- Python syntax compilation passed; live Render/PostgreSQL end-to-end test is not available here.


New Order Fix:
- Fixes AttributeError: Series object has no attribute 'city' by safely reading City/State columns regardless of SQL alias casing.


Version 5 fixes:
- Pending to Dispatch City KeyError fixed with case-safe Series access.
- Order details City/State/Address lookups made case-safe.
- PostgreSQL connection pool tuned for multi-user responsiveness.
- Python syntax compilation passed. Live performance and database tests require deployment environment.


Version 6 - PostgreSQL deadlock fix:
- init_db is cached once per Streamlit process.
- PostgreSQL schema initialization is serialized using transaction-level advisory lock.
- Adds a 30-second local lock timeout for schema DDL.
- This prevents simultaneous app sessions/workers from running ALTER TABLE migrations concurrently.
- Python syntax compilation passed. A live PostgreSQL multi-session test is still required.


Version 7 report/PDF improvements:
- Explicitly quoted PDF item aliases preserve Particulars/SKU Code on PostgreSQL.
- Party-wise pending view shows Total SKU Qty and Total Amount metrics.
- Party-wise pending PDF includes total SKU quantity and amount and now has inline PDF preview.
- Dispatched history shows per-SKU dispatched quantity and amount, plus total metrics.
- Dispatched history PDF includes totals and inline preview.
- Python syntax compilation passed; live database verification is still required.


Version 8 updates:
- Fixed Pending to Dispatch dispatched/cancelled quantity alias handling across PostgreSQL/SQLite.
- Removed inline PDF preview from Dispatched History; PDF download remains.
- Order List Edit navigates to New Order with selected order ID.
- Order List Delete removes dependent size rows and order items in one transaction, after dispatch/cancellation history checks.
- Python syntax compilation passed; live Render verification remains required.


Version 9 fixes:
- Order List Edit no longer mutates top_main_navigation after widget creation; navigation is applied at the start of the next run.
- Delete button is available for admin on orders with no dispatch history, including zero-pending/cancelled orders, subject to cancellation-history protection.
- Dashboard metric and performance errors are isolated so login does not crash the entire dashboard; exact DB errors are shown for diagnosis.
- Python syntax compilation passed. Live Render/PostgreSQL end-to-end testing remains required.


Version 10 requested complete changes:
- Fixes edit-mode discount Series access for PostgreSQL-normalized Discount column.
- Order List Edit opens inline below the Order List and does not navigate to New Order.
- Order edit saves return to Order List; Close Edit control included.
- Explicit Delete confirmation with YES/NO retained for invoices; dispatch/cancellation history remains protected.
- Admin Panel: non-admin users can be deleted with YES/NO confirmation; admin accounts and current logged-in account are protected.
- Backup & Restore: Create Current Backup generates a current .db snapshot and offers a download.
- Added order_no index for list/search performance.
- Python syntax compilation passed. Live Render/PostgreSQL testing is not possible from this build environment; deploy only after taking a database backup.

Additional v10.1 hardening:
- Fixed the second edit-mode discount access (old.discount) using safe Series.get for PostgreSQL's Discount alias.
- Top navigation Backup no longer builds a database snapshot on every rerun; it prepares the snapshot only when clicked.
- Order List no longer runs two PDF-related queries for every listed order on every rerun. PDF data is fetched only after the selected row's PDF button is clicked.
- Invoice deletion now explicitly removes cancellation child rows before sizes/items/order; dispatched orders remain protected.
