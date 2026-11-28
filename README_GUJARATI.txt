SHUBHVASTRA - COMPLETE STREAMLIT RUN PACKAGE

Aa package ma software run/deploy karva mate jaruri application ane setup files aapeli chhe.

FILES
1. app.py                  - Updated Shubhvastra application
2. requirements.txt        - Python packages/dependencies
3. run_windows.bat         - Windows par local run karva
4. .streamlit/config.toml  - Streamlit configuration
5. .gitignore              - Local database/password files GitHub par upload thata rokva
6. static/                 - Optional logo/assets folder (app logo na male to text fallback batave chhe)

WINDOWS PAR RUN KARVANI RIT
1. ZIP Extract All karo.
2. Python 3.10 ke navi version install karo: https://www.python.org/downloads/windows/
3. Python install karta vakhat 'Add python.exe to PATH' tick karo.
4. run_windows.bat par double-click karo.
5. Pehli vaar internet thi requirements install thase. Pachhi Streamlit browser ma open thase.
6. Pela run par Initial Admin Setup screen ma tamaru admin username/password banao.

STREAMLIT CLOUD / GITHUB PAR DEPLOY
1. ZIP extract kari badhi files GitHub repository na root ma upload karo.
2. Streamlit Cloud ma Main file path = app.py rakho.
3. requirements.txt repository root ma hovu joie; Streamlit Cloud te automatic install karse.
4. Cloud deployment mate managed PostgreSQL database banao ane Streamlit App Settings > Secrets ma DATABASE_URL set karo.
5. DATABASE_URL ma provider ni actual connection string mukvi. Sample/placeholder URL nahi.

DATABASE / DATA SAFETY
- Aa install package ma koi live database (.db) mukeli nathi, jethi tamaro existing business data overwrite na thay.
- Local run ma app.py ni sathe shubhvastra_local.db automatic create thase.
- Cloud par permanent/shared data mate PostgreSQL + DATABASE_URL vapro. Streamlit Cloud ni local file permanent storage nathi.
- Tamari existing production DATABASE_URL / PostgreSQL database ne badalsho nahi.
- Koi pan database migration/restore karta pehla full backup jarur lo.
- `shubhvastra_backup_2026-11-24.zip` data backup chhe; aa software installation package nathi. Ene app folder ma extract kari database replace na karsho.

LOGO FILES
- App static/shubhvastra_logo.png ane PDF static/trishiv_logo.jpg hoy to vapre chhe.
- Aa optional files na hoy to app text fallback vapre chhe; app start thava mate mandatory nathi.

NOTE
Aa package latest patched Streamlit app.py par aadharit chhe. Windows local run ane Streamlit Cloud deployment mate setup files include kari chhe. User-specific PostgreSQL URL, credentials, existing database ane optional logo files security/data safety mate ZIP ma embed nathi.


RESTORE ERROR FIX (2026-11-28)
- Restore Uploaded Backup button mate missing restore_full_backup() function add kari chhe.
- .db/.sqlite/.sqlite3 ane app Full Backup ZIP support kare chhe.
- Restore pehla database integrity ane required tables validate thay chhe.
- Restore transaction all-or-nothing chhe; error thay to live database adhooru replace nahi thay.
- Uploaded .db ane Export Parties CSV source files read-only chhe; app temne edit/delete karti nathi.
- Restore live database na records ne uploaded backup na records thi replace kare chhe. Restore karta pehla current live backup jarur download karo.
- Export Parties CSV alag export file chhe; ene Restore Uploaded Backup ma upload na karsho.


SHUBHVASTRA 13 CHANGE UPDATE (2026-11-28)
1. openpyxl dependency added; CSV fallback if Excel engine unavailable.
2. Order List keeps pending-only edit; fully dispatched/cancelled orders read-only; edits retain same order.
3. Agent name appears in PDF only for AGENT reference; Agent PDF, Staff PDF and Staff ORDER PDF buttons. Staff ORDER PDF hides party phone/address.
4. Dispatch Date selector defaults to current date; Bill No. and Details captured per dispatched piece; history grouped by order/SKU.
5. SKU Wise Pending Report PDF/CSV download.
6. SKU Wise Pending Size Total PDF/CSV download.
7-8. Table contents center aligned through app styling.
9. Full backup includes all database tables, user access, SKU, parties, orders, dispatch history and party CSV.
10. PDF file naming uses OrderNumber_PartyName.
11. Utilities submenu split into Order List, Item Master, Agent Master, Cancelled Orders, Admin Panel, Backup & Restore.
12. Agent Name mapping appears only when role=Agent and is required.
13. Existing passwords are not displayed (secure hashes); Admin can reset passwords.

IMPORTANT: Keep your live DATABASE_URL secret unchanged. Uploaded .db and CSV source files are separate and are not included/replaced by this code ZIP. Back up live DB before any restore.
