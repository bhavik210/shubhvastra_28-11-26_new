SHUBHVASTRA MOBILE VIEW + WHATSAPP PDF SHARE UPDATE

Update:
1. New Order mobile view: SKU row full width, M/L/XL/XXL size inputs aligned in one row, Discount/WSP Rate/QTY arranged compactly, and item Amount shown in a mobile-only summary strip.
2. Pending to Dispatch mobile view: each selected piece is displayed in a responsive card layout with Order No, Order Date, SKU, Size, Dispatch, Qty and Cancel controls arranged for phone screens.
3. New Order PDF prompt: Agent PDF and Staff PDF each include a Share PDF on WhatsApp action.
   - On supported mobile browsers, the native share sheet can share the PDF file; select WhatsApp.
   - On desktop or browsers without file sharing, WhatsApp Web opens with a prepared message. Download the PDF and attach it manually in the chat.
4. Desktop layout rules remain unchanged for New Order item rows and Pending to Dispatch piece rows.

Deployment:
- Replace app.py in GitHub with this package's app.py.
- Keep requirements.txt and static assets as they are.
- Do not restore or replace your database.
- Reboot Streamlit Cloud after commit.

Validation:
- Python syntax check passed.
- ZIP integrity check passed.
- Live mobile device / WhatsApp account integration testing has not been performed.
