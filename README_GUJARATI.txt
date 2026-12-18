SHUBHVASTRA - PARTY MASTER UPDATE

આ ZIP માં app.py અને requirements.txt છે.

નવા ફેરફારો:
1. Party Master માં દરેક Party દેખાશે. Order ન હોય તો Qty અને Amount 0 રહેશે.
2. Total Order Qty અને Amount.
3. Pending Order Qty અને Amount.
4. Dispatched Order Qty અને Amount.
5. આ આંકડા orders, dispatch અને cancellation records પરથી દરેક page rerun પર live database માંથી ગણાશે.
6. Party Name પ્રથમ column horizontal scroll દરમિયાન freeze રહેશે.
7. Edit Party માં legacy database ના Address/City/State capitalized column names ને કારણે આવતો KeyError: 'address' fix.

DEPLOY:
1. ZIP extract કરો.
2. GitHub repository માં જૂની app.py ને આ ZIP ની app.py થી replace કરો.
3. requirements.txt પણ replace કરો.
4. Commit/Push કરો અને Streamlit Cloud deployment પૂર્ણ થવા દો.
5. Deployment પછી Party Master ખોલીને values ચકાસો.

નોંધ: આ app code update છે. Live database ને આ ZIP દ્વારા બદલવામાં આવતો નથી.
