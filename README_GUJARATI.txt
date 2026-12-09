SHUBHVASTRA - BUTTON ORDER & COLOR FIX

Changes:
- Admin view: Backup button is on the LEFT and Logout button is on the RIGHT.
- Backup has a strong blue background (#1769AA) with white text.
- Logout has a strong dark red background (#B42318) with white text.
- Added resilient CSS selectors for Streamlit keyed widget wrappers so the styles apply to the actual buttons.
- Backup is only rendered for is_admin() users. Staff and all non-admin users see Logout only.
- Backup download still uses the existing complete database snapshot function and downloads .db.
- Existing database, business records, logos, requirements and application features are preserved.

Deployment:
1. Backup current GitHub app.py.
2. Extract this ZIP and replace app.py in GitHub.
3. Do not replace the database, requirements.txt, logos or Secrets.
4. Commit and reboot Streamlit Cloud.

Validation:
- Python syntax check passed.
- ZIP integrity check passed.
- Confirm final visual colors and admin/non-admin visibility in live app after deployment.
