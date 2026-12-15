SHUBHVASTRA ORDER MANAGEMENT SYSTEM — COMPLETE SOURCE PACKAGE
Build: 2026.12.15-v11-series-safe

આ ZIP માં સંપૂર્ણ source code અને જરૂરી assets સામેલ છે.

ફાઇલોમાં સામેલ:
- app.py: મુખ્ય Streamlit application
- requirements.txt: Python packages
- static/: Shubhvastra અને Trishiv logos
- .streamlit/config.toml: Streamlit configuration
- run_windows.bat: Windows પર local run કરવા માટે

મહત્વપૂર્ણ સુધારો:
- Edit Order માં PostgreSQL result column Discount નામે આવે ત્યારે Series attribute access થી થતી AttributeError દૂર કરવા old order SKU, rate અને discount માટે safe Series.get() વપરાય છે.
- Edit Order માં old discount read કરતી બીજી જગ્યા પણ safe get() વાપરે છે.
- અગાઉના Order List inline edit, Delete confirmation અને dispatched order protection, user deletion safeguards, current DB backup download અને query performance સુધારા જાળવ્યા છે.

LOCAL RUN:
1. Python 3.11 અથવા વધુ નવું version install કરો.
2. ZIP extract કરો.
3. આ folder માં Terminal / Command Prompt ખોલો.
4. ચલાવો: pip install -r requirements.txt
5. ચલાવો: streamlit run app.py

RENDER DEPLOY:
- GitHub repository માં આ ZIP extract કર્યા પછીની અંદરની files upload/commit કરો.
- Root directory માં app.py અને requirements.txt હોવા જોઈએ.
- Build command: pip install -r requirements.txt
- Start command: streamlit run app.py --server.port $PORT --server.address 0.0.0.0
- Render Environment માં DATABASE_URL PostgreSQL connection string સેટ કરો.
- જૂની app.py ને નવી app.py થી replace કરીને commit/push કર્યા પછી Render deploy complete થાય ત્યાં સુધી રાહ જુઓ.

DEPLOY VERIFY:
- Render Logs માં આ build string શોધો: 2026.12.15-v11-series-safe
- આ string દેખાતી ન હોય તો નવો app.py deploy થયો નથી.
- Edit Order ફરી test કરો.

નોંધ:
- આ package source-level compile અને static checks પાસ કરે છે. Live Render/PostgreSQL credentials અને production database સામે end-to-end test અહીંથી કરવામાં આવ્યો નથી.
- DATABASE_URL અથવા password આ ZIP માં સામેલ નથી. તેને Render Environment માં જ સુરક્ષિત રીતે સેટ કરો.
- Production deploy પહેલાં database backup લો.
