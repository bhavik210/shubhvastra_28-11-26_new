SHUBHVASTRA PostgreSQL Restore Fix

Files:
- app.py: patched restore logic
- requirements.txt: dependencies

Install:
1. Backup your current Render PostgreSQL database before deploying.
2. Replace app.py in your GitHub repository with this app.py.
3. Keep your existing static/ folder, logos, and other project files unchanged.
4. Keep requirements.txt or merge it with your existing dependencies if it has extra packages.
5. Commit to GitHub and wait for Render deployment to become Live.
6. Before retrying restore, download and retain a fresh backup of the current PostgreSQL database.

What changed:
- Checks SQLite PRAGMA integrity_check and foreign_key_check before restore.
- Removes unsafe fallback that reused an unmapped source parent ID.
- Raises a clear error and rolls back the transaction if a parent mapping is missing.
- Does not delete or overwrite existing live records.

Important:
The uploaded files included app.py and requirements.txt, but not the original .db backup. Therefore the actual backup's data integrity could not be inspected or a full migration test performed.
