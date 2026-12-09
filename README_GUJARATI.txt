SHUBHVASTRA - LOGOUT & BACKUP BUTTON LAYOUT UPDATE

Changes:
- Logout and Backup actions now appear side-by-side in the top navigation.
- Logout button has a distinct dark red background with high-contrast white text.
- Backup button has a distinct blue background with high-contrast white text.
- Backup remains visible only when is_admin() is true. Staff and other non-admin roles do not get the Backup button.
- Backup still downloads the current complete database snapshot (.db) using the same helper as Utilities > Backup & Restore.
- Existing navigation, Logout action, database, reports, orders, logos and other features are unchanged.

Deployment:
1. Keep a copy of the current GitHub app.py.
2. Extract this ZIP and replace app.py in GitHub.
3. Do not replace database, requirements.txt, logos or Streamlit Secrets.
4. Commit changes and reboot the Streamlit app.

Validation:
- Python AST syntax check passed.
- ZIP integrity check passed.
- Verify role-based visibility and download after deploying to Streamlit Cloud.
