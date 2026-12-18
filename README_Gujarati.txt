SHUBHVASTRA PARTY MASTER UPDATE

આ અપડેટમાં અગાઉની Backup & Restore અને બે Download વિકલ્પોની આવૃત્તિ જ આધાર તરીકે રાખવામાં આવી છે.

ફેરફારો:
1. Party Master માં Total Order Qty/Amount, Pending Order Qty/Amount અને Dispatched Order Qty/Amount ઉમેર્યા.
2. Order ન હોય તેવી Party પણ દેખાશે અને તેના આંકડા 0 રહેશે.
3. Party Name નો પહેલો column horizontal scroll દરમિયાન freeze રહેશે.
4. Address/City/State ના જૂના Capitalized database columns ને startup સમયે lowercase નામે સુરક્ષિત રીતે rename કરવાની migration ઉમેરેલી છે.
5. Party Edit માં address/city/state માટે safe defaults રાખ્યા છે, જેથી KeyError: address ન આવે.

Deployment પહેલાં હાલના Live Database નો Full Backup જરૂર લો.
GitHub માં app.py અને requirements.txt replace કરીને commit કરો.
આ ફાઇલ compile અને SQLite sample database query test પાસ કરે છે; Live server પર deployment test થયેલું નથી.
