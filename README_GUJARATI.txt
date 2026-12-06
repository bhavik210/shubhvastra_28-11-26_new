SHUBHVASTRA ORDER LIST - PROFESSIONAL MOBILE VIEW UPDATE

What changed:
- Utilities > Order History / Order List now uses a responsive mobile card layout.
- On phones, each order appears in a compact two-column information card with visible labels:
  Order No., Order Date, Party Name, Total Qty, Pending Qty, Amount, Agent Name.
- Edit, PDF and Delete actions remain available according to the existing permission and pending/dispatch rules.
- Desktop retains the existing wide multi-column Order List layout.
- Search, PDF generation, edit/delete behavior and database queries are preserved.

Deployment:
1. Back up the current GitHub app.py.
2. Extract this ZIP.
3. Replace app.py in the GitHub repository.
4. Keep requirements.txt, database, logos, Streamlit secrets and other configuration unchanged.
5. Commit and reboot the Streamlit app.

Validation:
- Python AST syntax validation passed.
- ZIP integrity validation passed.
- Live mobile/desktop visual testing requires deployment in the user's Streamlit environment.
