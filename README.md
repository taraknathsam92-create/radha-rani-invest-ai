# IPO Intelligence AI — Starter v0.1

A beginner-friendly Streamlit prototype for tracking Mainboard and SME IPOs.

## What this starter includes
- Responsive browser dashboard (laptop and mobile browser)
- Bengali / English interface toggle
- Mainboard and SME IPO records
- Manual IPO entry
- CSV import / export
- Preliminary calculations from entered data

## Important
This starter does **not** connect to live NSE/BSE data or an AI model yet.
The sample IPO is fictional. Do not use sample or manually entered values as verified investment data.
GMP is unofficial. The app does not provide investment advice.

## Run on Windows
1. Install Python 3.11 or later from https://www.python.org/downloads/
2. During installation, tick "Add Python to PATH".
3. Extract this ZIP folder.
4. Open Command Prompt in the extracted folder.
5. Run:

   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py

6. The app opens in your browser, usually at http://localhost:8501

## Run on Mac / Linux
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   streamlit run app.py

## Next development stages
1. Replace manual-only data with permitted official / licensed data sources.
2. Store source URL, fetched-at timestamp, and data quality status for every field.
3. Add OpenAI API integration using server-side secrets.
4. Add authentication, family accounts, roles, and secure cloud database.
5. Deploy with HTTPS and backups.

## Do not publish secrets
When API keys are added, store them in Streamlit secrets or environment variables.
Never commit secrets to GitHub.
