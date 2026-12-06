SHUBHVASTRA - STREAMLIT REQUIREMENTS INSTALL FIX

Cause identified:
The previous requirements.txt contained the Altair dependency with a literal "\\n" at the end of its version constraint. This can make pip reject the requirement line during Streamlit Cloud dependency installation.

Fix:
- Removed the unnecessary explicit Altair line from requirements.txt.
- Streamlit itself installs its compatible Altair dependency.
- Kept the professional 2D column graph implementation unchanged.
- Kept all other application files, logos, configuration and requirements unchanged.

Deployment:
1. Extract this ZIP.
2. Replace app.py and requirements.txt in GitHub (or at minimum requirements.txt).
3. Keep database, Streamlit secrets, logos and other configuration unchanged.
4. Commit and reboot Streamlit Cloud.

Validation:
- Python syntax check passed.
- ZIP integrity check passed.
- Requirements file checked for malformed literal escape sequences.
- Live Streamlit Cloud installation must be confirmed after deployment.
