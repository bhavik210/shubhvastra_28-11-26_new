SHUBHVASTRA DASHBOARD - PROFESSIONAL 2D COLUMN GRAPH UPDATE

Changes:
- Month Wise Quantity and Amount charts now use grouped 2D vertical column charts.
- Year Wise Quantity and Amount charts now use grouped 2D vertical column charts.
- Each chart has a clear X-axis title (Month / Year) and Y-axis title (Quantity (Pcs) / Amount (₹)).
- Added consistent series legend for Total Order, Dispatched and Pending.
- Added hover tooltips, readable labels, gridlines and a professional restrained color palette.
- Existing dashboard filters, summary cards, data calculations, tables and other app pages remain unchanged.

Dependency:
- Added altair>=5.0,<6.0 to requirements.txt for explicit chart dependency.

Deployment:
1. Keep a backup of the current app.py.
2. Extract this ZIP and replace app.py and requirements.txt in GitHub.
3. Keep database, logos, Streamlit secrets and other configuration unchanged.
4. Commit and allow Streamlit Cloud to install the Altair dependency and reboot.

Validation:
- Python syntax validation passed.
- Live Streamlit visual testing must be completed after deployment.
