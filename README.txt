SHUBHVASTRA - BACKUP & RESTORE UPDATE

Included:
- app.py: Updated Streamlit application source.

Changes:
1. Backup download area now has only two direct-download controls:
   - Full ZIP File Download
   - Database (.DB) File Download
2. Removed the Prepare-then-Download flow.
3. Removed the separate Parties CSV download control and CSV from the Full ZIP.
4. Database engine and DATABASE_URL status are displayed together on one line.
5. Restore remains merge-only: it adds missing records and does not delete/overwrite existing live rows; primary/unique-key matches are skipped.

Deployment:
Replace the existing repository app.py with this app.py and commit/push to GitHub.
Keep the existing requirements.txt and other project files unchanged.

Important:
The accessible source file used for this update did not contain the UI section titled
'3. માત્ર Dispatched / Pending Status Update'. Therefore, if that section is still
visible in the currently deployed app after this update, send the exact currently
deployed app.py so that section can be removed from that matching source revision.
The app was syntax-compiled; no connection to the live database was made.
