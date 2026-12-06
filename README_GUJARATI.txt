SHUBHVASTRA DASHBOARD + PENDING / DISPATCHED REPORTS UPDATE

1. Dashboard keeps Total Parties, Total Agents, Total SKU, Total Orders and Pending Orders cards; removes the All Parties table.
2. Adds separate Month Wise and Year Wise growth reports. Month Wise has Year and Month filters. Separate Quantity and Amount graphs show Total Order, Dispatched and Pending measures. Year Wise has a year filter and the same six measures.
3. Party Wise Pending Report selected-party PDF has one PDF button and includes Party Name, Phone, Address, City, State, GST, Reference, Agent, Transport Name/ID, pending items and totals. CSV includes party details and total pending qty/amount.
4. Agent Wise Pending Report has one PDF button with Agent Name in the PDF heading and pending qty/amount totals. CSV includes Agent Name.
5. Party Wise Dispatched History PDF includes party details, dispatched item rows and Total Dispatched Qty / Amount. Amount uses dispatched qty, piece rate and discount.

Deploy by replacing app.py in GitHub. Keep requirements.txt, logos, Secrets, DATABASE_URL and the live database unchanged. No database restore is needed.

Validation: Python compile passed; dashboard aggregation SQL tested on a matching sample SQLite schema. Live Streamlit/PDF visual testing remains pending after deployment.
