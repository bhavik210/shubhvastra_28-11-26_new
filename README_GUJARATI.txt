SHUBHVASTRA - SAFE RESTORE RECOVERY PACKAGE

Gujarati instructions:
1. GitHub repository નો હાલનો backup રાખો.
2. આ ZIP extract કરો અને app.py ને repository માં replace કરો.
3. requirements.txt માં હાલના project ના બધા જરૂરી packages જાળવો; આ ZIP નું requirements.txt મૂળ package જેવું જ છે.
4. Commit/push કરો. Render deploy પૂર્ણ થાય ત્યાં સુધી રાહ જુઓ.
5. Restore પહેલાં Render PostgreSQL નો backup લો.
6. Admin > Utilities > Backup & Restore માં Full Backup ZIP upload કરો.

Important data safety:
- Uploaded source .db file is never modified by this code.
- Existing live rows are not deleted or overwritten.
- Valid parent/child records are restored with verified ID mapping.
- Orphan rows whose parent is absent in the source backup are stored verbatim as JSON in PostgreSQL table restore_recovery_records. Descendant rows are also quarantined if their parent row could not be restored.
- The software does NOT invent order number, SKU, rate, party, or parent links.
- Quarantined rows are retained for later manual recovery; they will not appear as normal order lines until their missing parent information is available.

Observed in supplied 2026-12-15 backup:
- SQLite integrity_check = ok.
- 905 order_items rows; 3,670 order_item_sizes rows.
- 147 distinct order_item_id values referenced by order_item_sizes have no matching order_items row (404 size rows).
- SQLite PRAGMA foreign_key_check returns zero because the source schema does not declare these foreign keys.
- Therefore source database is structurally readable but contains orphaned relationships. This package preserves these rows in recovery storage rather than fabricating missing item details.

Validation performed: Python syntax compilation only. This package has not been deployed to your Render service or run against your live PostgreSQL account. Take a fresh database backup before use.
