SHUBHVASTRA COMPLETE ERP — STREAMLIT + POSTGRESQL + VPS
Build: Initial ERP Foundation / Phase 1
Language: Gujarati guide | Timezone: Asia/Kolkata

આ ZIP માં શું છે?
- હાલનું Shubhvastra Order Management app.py (existing features જાળવીને)
- erp_modules.py: નવા ERP modules
- Additive ERP database schema migration
- Dockerfile + docker-compose.yml + Caddy HTTPS reverse proxy
- PostgreSQL persistent volume
- Backup અને Restore scripts
- તમારા upload કરેલા Trishiv અને Shubhvastra logo files

નવા modules:
1. Inventory Management (Stock In/Out, Size-wise stock, movement register)
2. Production Management (Work Orders, Cutting, Stitching, Finishing, Ready, Rejected)
3. Suppliers & Purchase (Supplier Master, Purchase Order, Receive to Stock)
4. Quotation / Proforma (Party-wise quotation register)
5. Sales & Payments (Invoice, payment receipt, outstanding balance)
6. Business Analytics (Monthly Orders, Top SKU reports)
7. Team & Audit (ERP module activity log)
8. WhatsApp & Barcode (WhatsApp Click-to-Chat message builder, Barcode PDF)
9. Tally & Export (CSV exports for invoices and payments)

IMPORTANT DATA SAFETY:
- ZIP માં કોઈ live database અથવા .db file સામેલ નથી.
- Existing tables (agents, parties, orders, order_items, order_item_sizes, order_dispatches,
  order_size_cancellations, sku_master, users) ને delete/replace કરવામાં આવતા નથી.
- New modules માટે માત્ર erp_* tables CREATE થાય છે.
- Existing business data import/migration કરતાં પહેલાં full PostgreSQL backup લો.
- 28-11-2026 SQLite backup ને latest live data માનીને સીધું production માં restore ન કરશો;
  હાલનું live PostgreSQL data વધુ નવું હોઈ શકે છે.

VPS DEPLOYMENT (Ubuntu 22.04/24.04):
1. Domain નું DNS A record તમારા VPS IPv4 પર point કરો.
2. VPS firewall માં SSH (22), HTTP (80), HTTPS (443) allow કરો.
3. Docker Engine અને Docker Compose Plugin install કરો.
4. ZIP extract કરીને project folder માં જાઓ.
5. cp .env.example .env
6. .env માં DOMAIN, ACME_EMAIL અને લાંબો unique POSTGRES_PASSWORD મૂકો.
7. chmod +x scripts/*.sh
8. docker compose up -d --build
9. docker compose ps અને docker compose logs -f app થી status જુઓ.
10. Browser માં https://તમારું-domain ખોલો. First Admin Setup screen આવશે.

DATABASE MIGRATION — સૌથી સુરક્ષિત રીત:
Option A (ભલામણ): હાલનું live PostgreSQL જ રાખો.
- જો હાલનું DATABASE_URL PostgreSQL છે અને VPS થી network/SSL દ્વારા reachable છે,
  તો .env માં DATABASE_URL=postgresql+psycopg://... મૂકો. docker-compose.yml આ value હોય તો existing DB વાપરશે.
- આ રીતે data copy કરવાની જરૂર નહીં પડે. Production DB માટે પહેલા backup લો.

Option B: PostgreSQL ને VPS ના Docker PostgreSQL માં ખસેડવું.
- હાલના live PostgreSQL provider માંથી pg_dump -Fc backup લો.
- VPS પર app શરૂ કરતાં પહેલાં target DB ને અલગ રીતે provision કરો અને pg_restore કરો.
- Restore બાદ parties, orders, dispatches, users વગેરે counts verify કરો.
- Verification થયા પછી જ app ને VPS DB URL પર switch કરો.
- જૂના DB ને તરત delete ન કરશો; rollback માટે થોડા દિવસ રાખો.

BACKUP:
- ./scripts/backup_postgres.sh
- Output backups/ માં આવશે. Backup files ને off-site location પર copy કરો.

RESTORE:
- ./scripts/restore_postgres.sh backups/your_backup.dump
- આ command target DB objects replace કરી શકે છે. ફક્ત fresh backup અને explicit confirmation પછી જ ચલાવો.

SECURITY:
- .env ને GitHub પર ક્યારેય upload ન કરશો.
- POSTGRES_PASSWORD માટે લાંબો unique alphanumeric password વાપરો (DATABASE_URL માં special-character URL encoding મુશ્કેલી ટાળવા). Password કોઈને share ન કરશો.
- SSH key authentication અને firewall ઉપયોગ કરો.
- Regular off-site backup અને restore drill રાખો.

CURRENT LIMITATIONS / NEXT DEVELOPMENT:
- This is the initial integrated ERP foundation, not yet a fully production-validated ERP.
- Quotation currently supports one SKU/size line per quotation; multi-line PDF and convert-to-order workflow are next.
- Sales invoices are manual amount entry; automatic GST line calculation and direct dispatch-to-invoice linking are next.
- Production currently tracks garment stage quantities and posts ready quantity to finished stock; raw-material BOM and job-work costing are next.
- WhatsApp feature opens a pre-filled Click-to-Chat link; automated WhatsApp Business API messages require approved API credentials/templates.
- Tally integration currently provides CSV exports; direct Tally connector/import mapping needs separate validation.
- Team activity logs track new ERP module actions. Legacy order/dispatch pages need user attribution integration in a later step.
- Run user acceptance testing on a staging copy before using for live billing/stock.

Do not replace your existing live database with the ZIP. This ZIP contains application code and deployment files only.
