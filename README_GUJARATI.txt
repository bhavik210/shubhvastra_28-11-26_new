SHUBHVASTRA MOBILE LAYOUT FIX V2

The previous mobile CSS only activated below 700px. The supplied screenshots are around 948-1000px wide, so the mobile layout breakpoint did not activate. This update changes only the New Order item-card and Pending to Dispatch responsive breakpoints to 1100px and explicitly forces Streamlit columns into compact horizontal rows.

New Order on mobile/tablet:
- SKU full width
- M/L/XL/XXL share one row
- Discount / WSP Rate / QTY share one row
- Amount strip stays mobile-only

Pending to Dispatch on mobile/tablet:
- Card layout
- Order No + Order Date in first row
- SKU Code + Size in second row
- Dispatch + Order Qty + Cancel in third row

Desktop screens above 1100px retain the existing layout. WhatsApp sharing and all existing app features remain in the package.

Deployment:
1. Replace only app.py in GitHub.
2. Keep requirements.txt, static logo files, secrets and database unchanged.
3. Commit and reboot Streamlit Cloud.

Validation: Python syntax and ZIP integrity passed. Device/browser visual testing remains required.
