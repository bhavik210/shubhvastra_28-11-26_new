SHUBHVASTRA ORDER MANAGEMENT SYSTEM - V13

આ ZIP માં સંપૂર્ણ Streamlit app source, requirements, logos અને configuration છે.

V13 ફેરફાર:
- Backup & Restore માંથી અનાવશ્યક restore info text દૂર કર્યું.
- અલગ Current Backup (.db) વિભાગ અને તેનું download control દૂર કર્યું.
- Automatic Server Backup (.db) ઉમેર્યું: app process ચાલતું હોય ત્યારે દર 1 કલાકે server folder માં snapshot બનાવે છે.
- Backup ની છેલ્લી તારીખ/સમય (IST), server path અને filename Backup & Restore પેજ પર દેખાય છે.
- 30 દિવસથી જૂના auto-backup files સાફ થાય છે.

DEPLOY / SERVER STORAGE અંગે મહત્વપૂર્ણ નોંધ:
Automatic backup server ના filesystem માં લખાય છે. Render પર સામાન્ય filesystem redeploy/restart પછી ટકી રહે તેની ખાતરી નથી. Persistent backup માટે Render Dashboard માં service સાથે Persistent Disk જોડો અને Mount Path /var/data રાખો. ત્યારબાદ app માં આ folder આપમેળે પસંદ થશે. અથવા BACKUP_DIR environment variable માં persistent folder path આપો.

જો Persistent Disk જોડેલ ન હોય તો app folder ની backups/ directory વપરાશે; UI માં warning દેખાશે. Background backup worker app server process ચાલે ત્યારે જ કામ કરે છે.

સ્થાપન:
1. ZIP extract કરો.
2. GitHub repository માં app.py અને સાથેની જરૂરી files update કરો.
3. Commit / Push કરો અને Render માં Deploy Latest Commit કરો.
4. Render Persistent Disk mount path /var/data configure કરો.
5. Login કરીને Utilities > Backup & Restore ખોલો. Automatic Server Backup વિભાગમાં path અને છેલ્લો backup time તપાસો.

Python syntax compile ચકાસેલું છે. Live Render/PostgreSQL પર end-to-end test આ build માં કરવામાં આવેલ નથી.
