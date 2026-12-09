SHUBHVASTRA - QUICK DATABASE BACKUP BUTTON

Feature added:
- An admin-only "⬇ Backup" download button appears directly below the Logout button in the top navigation.
- Clicking it immediately downloads a .db file containing a current snapshot of all application database tables and records.
- It calls the same make_sqlite_database_backup() helper used by Utilities > Backup & Restore > Download Database File (.db).
- Filename format: shubhvastra_database_YYYY-MM-DD.db (India date, Asia/Kolkata).
- Non-admin users do not see the backup button, to protect party, order and user-access data.
- Existing Logout behavior and Utilities > Backup & Restore downloads remain unchanged.

Deployment:
1. Backup the current GitHub app.py.
2. Extract this ZIP.
3. Replace app.py in GitHub with the included app.py.
4. Keep requirements.txt, database, logos, Streamlit config and Secrets unchanged.
5. Commit changes and reboot Streamlit Cloud.

Validation:
- Python AST syntax check passed.
- ZIP integrity check passed.
- Live Streamlit UI/download test must be completed after deployment.
