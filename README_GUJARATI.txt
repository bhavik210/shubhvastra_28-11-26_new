SHUBHVASTRA PENDING TO DISPATCH MOBILE CARD FIX V3

Changes:
- Pending to Dispatch mobile cards now use a stronger responsive CSS selector that supports current and legacy Streamlit column test IDs.
- Metadata columns (Order No., Order Date, SKU Code, Size) are forced into a 2-column mobile layout.
- Dispatch, Order Qty, Cancel controls are forced into a compact 3-column row.
- Metadata text is larger and more readable.
- Cancel checkbox label is red.
- Desktop layout above 1100px retains the existing 7-column table row layout.
- Existing dispatch selection, quantity, cancellation, Bill No., Details and dispatch date logic is unchanged.

Deploy:
1. Replace app.py in GitHub with this package's app.py.
2. Keep requirements.txt, static logos, secrets and database unchanged.
3. Commit and reboot Streamlit Cloud.

Validation: Python syntax and ZIP integrity passed. Live device testing remains required.
