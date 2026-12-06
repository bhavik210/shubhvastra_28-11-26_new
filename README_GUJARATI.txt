SHUBHVASTRA AUTOMATIC YEAR EDITION UPDATE

Change:
- Header now displays the current year automatically:
  ORDER MANAGEMENT SYSTEM · YYYY EDITION
- Uses Asia/Kolkata (India) timezone, so the year changes at Indian local midnight on 1 January.
- Example: 31-12-2026 displays 2026 EDITION; from 01-01-2027 it displays 2027 EDITION.
- The displayed year is generated dynamically each time the app renders.

No database schema, records, reports, orders, logos, or business logic were changed.

Deploy:
1. Backup your current GitHub app.py.
2. Extract this ZIP.
3. Replace app.py in GitHub.
4. Keep requirements.txt, database, logos and Streamlit Secrets unchanged.
5. Commit and reboot Streamlit Cloud.

Validation:
- Python syntax check passed.
- ZIP integrity check passed.
- Live deployment visual check remains after publishing.
