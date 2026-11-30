SHUBHVASTRA - 3 REQUESTED CHANGES UPDATE

1) NEW ORDER MOBILE FIELD ORDER
- Mobile only: M, L, XL, XXL, Qty, Discount, Amount.
- Qty is moved immediately after XXL.
- WSP Rate remains available in desktop view and is hidden in mobile view to keep the requested mobile row compact.
- Desktop New Order layout and calculations are unchanged.

2) WHATSAPP SHARE
- Removed the two separate WhatsApp share buttons.
- One Share PDF on WhatsApp button remains.
- The single share button shares the Agent PDF (full party details).
- Agent PDF and Staff PDF download buttons remain unchanged.

3) RESTORE SUCCESS NOTIFICATION
- After a successful restore, the app saves a one-time success message in session state and reruns.
- The Backup & Restore page displays "Backup Restored Successfully!" with the counts of newly inserted records.
- Restore failures continue to show the error notification.

DEPLOYMENT
- Replace app.py in GitHub with this app.py.
- Keep requirements.txt, static logos, secrets and database unchanged.
- Do not restore or replace your live database just to deploy this code update.
- Commit changes and reboot Streamlit Cloud.

VALIDATION
- Python syntax check passed.
- ZIP integrity check passed.
- Live Streamlit Cloud / phone testing remains to be performed after deployment.
