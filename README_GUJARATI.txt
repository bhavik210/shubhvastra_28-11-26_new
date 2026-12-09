SHUBHVASTRA - GOOGLE DRIVE DATABASE BACKUP BUTTON

What this update does
- Adds an Admin-only "☁️ Backup" button directly under Logout.
- Clicking it creates a fresh portable SQLite .db snapshot from the live app database.
- Uploads it to your Drive folder:
  https://drive.google.com/drive/u/2/folders/1PPTh-R0wK4lqdhiYy8y9oHFUQe4VMBTz
- Uses one fixed filename: Shubhvastra_Latest_Database_Backup.db
- If that filename already exists in the folder, it updates that file rather than creating duplicate copies.
- After upload, a success notification and "Open Drive Folder" link are displayed.
- Includes existing app database tables (parties, agents, SKU, orders, dispatch/cancellation history, user access, etc.).
- No live database restore or delete is performed.

IMPORTANT: The app cannot upload to a private Drive folder just by opening its URL. Google Drive API credentials are required.

SETUP
1. In Google Cloud Console, create/select a project and enable Google Drive API.
2. Create a Service Account and download its JSON key.
3. Share the target Drive folder with the service account's client_email as Editor.
4. In Streamlit Cloud > Manage app > Settings > Secrets, add the full JSON fields like this
   (replace example values with the actual downloaded service-account JSON values):

[gdrive_service_account]
type = "service_account"
project_id = "YOUR_PROJECT_ID"
private_key_id = "YOUR_PRIVATE_KEY_ID"
private_key = '''-----BEGIN PRIVATE KEY-----
PASTE_COMPLETE_PRIVATE_KEY_HERE
-----END PRIVATE KEY-----
'''
client_email = "YOUR_SERVICE_ACCOUNT_EMAIL"
client_id = "YOUR_CLIENT_ID"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "YOUR_CLIENT_CERTIFICATE_URL"
universe_domain = "googleapis.com"

5. Save Secrets and reboot/redeploy Streamlit.
6. Login as Admin and click Backup below Logout. The latest database .db snapshot will upload.

GITHUB DEPLOYMENT
- Replace app.py and requirements.txt from this ZIP.
- Keep the database, logo assets, Streamlit config and other files unchanged.
- Store credentials only in Streamlit Secrets; never commit private keys to GitHub.

NOTES
- This feature uploads the database .db file only, not the Full Backup ZIP or Party CSV.
- Google Drive connector is not required; official Google Drive API is used.
- Live upload can only be verified after valid credentials are configured and the folder is shared.
- Syntax and ZIP integrity checks are performed on this package.
