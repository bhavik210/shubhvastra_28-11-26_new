SHUBHVASTRA RESTORE FIX v2

Fix:
- Resolve the SQLAlchemy Table vs ReportLab Table name collision that caused:
  "<Table@... unknown rows x unknown cols> ... invalid data type".
- ReportLab PDF tables continue to use Table.
- SQLAlchemy recovery table now uses SQLTable.

Deployment:
1. Extract this ZIP.
2. Replace app.py in your existing GitHub repository with this app.py.
3. Keep all other project files, folders, logos, images and assets unchanged.
4. Keep your existing requirements.txt if it contains additional dependencies; otherwise use the included file.
5. Commit to the same branch connected to Render and wait for deployment to finish.
6. Before retrying Restore, take a fresh PostgreSQL backup.
7. Upload your original .db or Full Backup ZIP and retry Restore.

IMPORTANT:
- The uploaded original .db is not modified by this code.
- The restore process does not delete or overwrite existing live rows.
- Records with missing parent references are retained in restore_recovery_records rather than linked to an incorrect order.
- Python syntax compilation passed. This is not an end-to-end test against your live Render database.
