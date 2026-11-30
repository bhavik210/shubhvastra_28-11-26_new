SHUBHVASTRA PENDING TO DISPATCH PROFESSIONAL MOBILE V4

Mobile view:
- Replaced the fragile wrapped 7-column layout with a dedicated 2x2 metadata grid for Order No., Order Date, SKU Code and Size.
- Original live Streamlit controls remain single-instance: Dispatch, Order Qty and Cancel are displayed in one aligned row.
- Cancel label is red; Dispatch label remains dark blue.
- Larger, readable labels and values with clean spacing and card separation.

Desktop:
- Existing 7-column row remains visible on desktop.
- Mobile-only metadata grid is hidden on desktop.
- Desktop layout and dispatch processing logic remain unchanged.

Deploy:
1. Replace app.py in GitHub with this package app.py.
2. Keep requirements.txt, static logos, Secrets and Database unchanged.
3. Commit and reboot Streamlit Cloud.
4. No database restore/migration is required.

Validation: Python syntax and ZIP integrity passed. Actual phone/browser visual testing still needs to be done after deployment.
