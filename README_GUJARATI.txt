SHUBHVASTRA - GOOGLE DRIVE FULL BACKUP UPDATE

આ update માં Utilities > Backup & Restore માં નવું button ઉમેર્યું છે:
"Upload Full Backup to Google Drive"

BUTTON શું કરશે?
- હાલના software માંથી Full Backup ZIP બનાવશે.
- ZIP માં Full Restore JSON, સંપૂર્ણ Database .db અને Party Master CSV સામેલ રહેશે.
- Agents, Parties, SKU, Orders, order items/sizes, Dispatch, Cancellation, History અને User Access tables backup માં સામેલ છે.
- ZIP ને તમારા Google Drive ના root / My Drive માં upload કરશે.
- દરેક upload માટે અલગ timestamp વાળું filename બનાવશે; જૂની backup file overwrite નહીં થાય.
- Upload સફળ થાય તો success notification અને Google Drive માં file ખોલવાની link બતાવશે.
- Upload નિષ્ફળ થાય તો error notification બતાવશે.

મહત્વપૂર્ણ: Google Drive upload ચલાવવા માટે એક વખત Google OAuth setup કરવું જરૂરી છે.
App માં Google login credentials hard-code કરેલા નથી. Security માટે credentials Streamlit Secrets માં જ રાખવાના છે.

A. GOOGLE CLOUD SETUP (એક વખત)
1. https://console.cloud.google.com/ ખોલો અને Google account થી login કરો.
2. નવો project બનાવો અથવા હાલનો project પસંદ કરો.
3. APIs & Services > Library માં Google Drive API શોધીને Enable કરો.
4. Google Auth Platform / OAuth consent screen માં app configure કરો.
   - External પસંદ કરો (જો તમારો Workspace internal-only ન હોય).
   - Test mode હોય તો તમારું Google account Test users માં ઉમેરો.
5. APIs & Services > Credentials > Create Credentials > OAuth client ID પસંદ કરો.
6. Application type: Desktop app પસંદ કરો.
7. OAuth client JSON download કરો. આ JSON file ગુપ્ત રાખો.

B. REFRESH TOKEN GENERATE કરવું (તમારા Windows Computer પર)
1. આ ZIP extract કરો.
2. Python installed હોય તે computer પર Command Prompt ખોલો.
3. Extract કરેલા folder માં જાઓ.
4. આ command ચલાવો:
   pip install google-auth-oauthlib google-api-python-client
5. આ command ચલાવો (JSON file નો path તમારી file પ્રમાણે આપો):
   python google_drive_auth_setup.py "C:\\Users\\YourName\\Downloads\\client_secret_xxxxx.json"
6. Browser ખુલશે. Google account પસંદ કરો અને Drive access Allow કરો.
7. Command Prompt માં [gdrive] થી શરૂ થતી values દેખાશે.

C. STREAMLIT CLOUD માં SECRET SET કરવું
1. Streamlit Cloud માં તમારું app ખોલો.
2. Manage app > Settings > Secrets ખોલો.
3. Setup script માંથી મળેલી values આ format માં paste કરો:

[gdrive]
client_id = "YOUR_CLIENT_ID"
client_secret = "YOUR_CLIENT_SECRET"
refresh_token = "YOUR_REFRESH_TOKEN"
token_uri = "https://oauth2.googleapis.com/token"

4. Save કરો અને app reboot થવા દો.
5. Utilities > Backup & Restore ખોલો.
6. "Upload Full Backup to Google Drive" button દબાવો.
7. Success notification અને Drive file link દેખાશે.

SECURITY
- OAuth client JSON, client_secret અને refresh_token ને GitHub માં ક્યારેય upload ન કરશો.
- Secrets ફક્ત Streamlit Cloud App Settings > Secrets માં રાખો.
- OAuth token એ Google Drive માં app દ્વારા બનાવેલી backup files માટે drive.file permission વાપરે છે.
- App કોઈ backup આપમેળે અથવા background માં upload કરતું નથી; Admin button દબાવે ત્યારે જ upload થાય છે.
- દરેક click નવું timestamped backup બનાવે છે.

DEPLOYMENT
1. આ ZIP extract કરો.
2. GitHub repository માં app.py અને requirements.txt replace કરો.
3. google_drive_auth_setup.py અને README_GUJARATI.txt repository માં રાખી શકો છો.
4. static logos, .streamlit/config.toml, database, Streamlit Secrets અને અન્ય existing app files delete/replace ન કરશો.
5. Commit changes કરો અને Streamlit app reboot થવા દો.
6. Google Drive feature વાપરતા પહેલાં ઉપરના OAuth Secrets configure કરેલા હોવા જરૂરી છે.

પહેલાના features પણ જાળવ્યા છે:
- New Order Mobile field order: M, L, XL, XXL, Qty, Discount, Amount.
- Single WhatsApp Share button.
- Restore success notification.
- Pending to Dispatch professional mobile card layout.

VALIDATION
- Python syntax compilation passed.
- ZIP integrity passed.
- Google Drive live upload માટે તમારા Google OAuth credentials અને Streamlit Secrets જરૂરી છે; credentials વગર actual upload test શક્ય નથી.
