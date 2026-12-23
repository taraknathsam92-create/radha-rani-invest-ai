import streamlit as st
import pandas as pd
import requests
from datetime import date

st.set_page_config(
    page_title="Radha Rani Invest AI",
    page_icon="🌸",
    layout="wide"
)

# LIVE IPO DATA FUNCTION
@st.cache_data(ttl=300)
def get_live_ipo_data():
    url = "https://www.nseindia.com/api/ipo-current-issue"

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Referer": "https://www.nseindia.com/"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )
        response.raise_for_status()
        return response.json()

    except Exception:
        return None


# SESSION DATA
if "ipo_data" not in st.session_state:
    st.session_state.ipo_data = pd.DataFrame([
        {
            "IPO Name": "Demo Industries Ltd",
            "Segment": "Mainboard",
            "Exchange": "NSE",
            "Open Date": "2026-12-01",
            "Close Date": "2026-12-03",
            "Price Band (₹)": "100-110",
            "Lot Size": 135,
            "Issue Size (₹ Cr)": 500,
            "Revenue (₹ Cr)": 800,
            "PAT (₹ Cr)": 55,
            "Debt (₹ Cr)": 120,
            "GMP (₹)": 12,
            "Subscription (x)": 8.5,
            "Status": "Example only"
        }
    ])

if "language" not in st.session_state:
    st.session_state.language = "বাংলা"

if "live_ipo_data" not in st.session_state:
    st.session_state.live_ipo_data = None


# LANGUAGE FUNCTION
def tr(bn, en):
    return bn if st.session_state.language == "বাংলা" else en


# SIDEBAR
st.sidebar.title("🌸 Radha Rani Invest AI")

st.session_state.language = st.sidebar.selectbox(
    "Language / ভাষা",
    ["বাংলা", "English"],
    index=0 if st.session_state.language == "বাংলা" else 1
)

page = st.sidebar.radio(
    tr("মেনু", "Menu"),
    [
        tr("ড্যাশবোর্ড", "Dashboard"),
        tr("IPO Database", "IPO Database"),
        tr("নতুন IPO যোগ করুন", "Add IPO"),
        tr("AI Analysis", "AI Analysis"),
        tr("তথ্য Import / Export", "Import / Export"),
        tr("গুরুত্বপূর্ণ নোট", "Important Notes")
    ]
)


# LIVE DATA REFRESH BUTTON
if st.sidebar.button("🔄 Refresh Live IPO Data"):

    with st.spinner("Fetching IPO data..."):
        live_data = get_live_ipo_data()

    if live_data:
        st.session_state.live_ipo_data = live_data

        added = 0
        updated = 0

        for ipo in live_data:

            symbol = ipo.get("symbol")

            if not symbol:
                continue

            existing = (
                st.session_state.ipo_data["Symbol"].astype(str).str.upper()
                == str(symbol).upper()
            ).any() if "Symbol" in st.session_state.ipo_data.columns else False

            if existing:
                continue

            new_row = {
                "IPO Name": ipo.get("companyName", ""),
                "Symbol": symbol,
                "Type": ipo.get("segment", ""),
                "Open Date": ipo.get("issueStartDate", ""),
                "Close Date": ipo.get("issueEndDate", ""),
                "Price Band": ipo.get("issuePrice", ""),
                "Subscription": ipo.get("noOfTime", "")
            }

            st.session_state.ipo_data = pd.concat(
                [st.session_state.ipo_data, pd.DataFrame([new_row])],
                ignore_index=True
            )

            added += 1

        st.sidebar.success(f"Live data fetched! {added} new IPO added.")

    else:
        st.sidebar.error("Live data পাওয়া যায়নি।")


# MAIN TITLE
st.title("🌸 Radha Rani Invest AI")

st.caption(
    tr(
        "Mainboard ও SME IPO গবেষণা, তুলনা এবং Listing Gain পরিকল্পনার জন্য",
        "Research, compare and plan around Mainboard and SME IPOs"
    )
)

df = st.session_state.ipo_data.copy()


# DASHBOARD
if page in ["ড্যাশবোর্ড", "Dashboard"]:

    st.subheader(
        tr("আপনার IPO Dashboard", "Your IPO Dashboard")
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        tr("মোট IPO রেকর্ড", "IPO records"),
        len(df)
    )

    c2.metric(
        "Mainboard",
        int((df["Segment"] == "Mainboard").sum())
    )

    c3.metric(
        "SME",
        int((df["Segment"] == "SME").sum())
    )

    st.info(
        tr(
            "এটি প্রাথমিক MVP। Demo Industries Ltd-এর তথ্য সম্পূর্ণ কাল্পনিক—বাস্তব IPO তথ্য নয়।",
            "This is an initial MVP. Demo Industries Ltd is fictional sample data, not a real IPO."
        )
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader(
        tr("Live IPO Data", "Live IPO Data")
    )

    if st.session_state.live_ipo_data:
        st.success(
            tr(
                "NSE থেকে ডেটা পাওয়া গেছে। নিচে প্রাপ্ত মূল তথ্য দেখুন।",
                "Data received from NSE. View the raw response below."
            )
        )

        st.json(st.session_state.live_ipo_data)

    else:
        st.warning(
            tr(
                "এখনও Live IPO Data পাওয়া যায়নি। Refresh বাটনে চাপ দিন।",
                "Live IPO data has not been fetched yet. Press Refresh."
            )
        )

    st.subheader(
        tr("পরবর্তী ধাপ", "Next steps")
    )

    st.write(
        tr(
            "IPO Database-এ তথ্য যোগ করুন, তারপর AI Analysis-এ গিয়ে প্রাথমিক হিসাব দেখুন।",
            "Add an IPO in the database, then open AI Analysis to review preliminary calculations."
        )
    )


# IPO DATABASE
elif page in ["IPO Database", "IPO Database"]:

    st.subheader("IPO Database")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


# ADD NEW IPO
elif page in ["নতুন IPO যোগ করুন", "Add IPO"]:

    st.subheader(
        tr("নতুন IPO-র তথ্য যোগ করুন", "Add a new IPO")
    )

    with st.form("add_ipo"):

        name = st.text_input(
            tr("কোম্পানির নাম", "IPO / Company name")
        )

        segment = st.selectbox(
            "Segment",
            ["Mainboard", "SME"]
        )

        exchange = st.selectbox(
            "Exchange",
            ["NSE", "BSE"]
        )

        col1, col2 = st.columns(2)

        with col1:

            open_date = st.date_input(
                tr("খোলার তারিখ", "Open date"),
                value=date.today()
            )

            close_date = st.date_input(
                tr("বন্ধের তারিখ", "Close date"),
                value=date.today()
            )

            price_band = st.text_input(
                tr(
                    "Price Band (যেমন 100-110)",
                    "Price band (e.g. 100-110)"
                )
            )

            lot_size = st.number_input(
                tr("Lot Size (শেয়ার)", "Lot size (shares)"),
                min_value=0,
                step=1
            )

        with col2:

            issue_size = st.number_input(
                "Issue Size (₹ Cr)",
                min_value=0.0,
                step=1.0
            )

            revenue = st.number_input(
                "Revenue (₹ Cr)",
                min_value=0.0,
                step=1.0
            )

            pat = st.number_input(
                "PAT (₹ Cr)",
                min_value=-100000.0,
                step=1.0
            )

            debt = st.number_input(
                "Debt (₹ Cr)",
                min_value=0.0,
                step=1.0
            )

        gmp = st.number_input(
            "GMP (₹) — unofficial",
            value=0.0,
            step=1.0
        )

        subscription = st.number_input(
            "Subscription (x)",
            min_value=0.0,
            step=0.1
        )

        submitted = st.form_submit_button(
            tr("IPO সংরক্ষণ করুন", "Save IPO")
        )

        if submitted:

            if not name.strip():

                st.error(
                    tr(
                        "কোম্পানির নাম লিখুন।",
                        "Please enter a company name."
                    )
                )

            else:

                row = {
                    "IPO Name": name.strip(),
                    "Segment": segment,
                    "Exchange": exchange,
                    "Open Date": str(open_date),
                    "Close Date": str(close_date),
                    "Price Band (₹)": price_band,
                    "Lot Size": int(lot_size),
                    "Issue Size (₹ Cr)": issue_size,
                    "Revenue (₹ Cr)": revenue,
                    "PAT (₹ Cr)": pat,
                    "Debt (₹ Cr)": debt,
                    "GMP (₹)": gmp,
                    "Subscription (x)": subscription,
                    "Status": "Manually entered"
                }

                st.session_state.ipo_data = pd.concat(
                    [
                        st.session_state.ipo_data,
                        pd.DataFrame([row])
                    ],
                    ignore_index=True
                )

                st.success(
                    tr(
                        "তথ্য যোগ হয়েছে।",
                        "IPO record added."
                    )
                )


# AI ANALYSIS
elif page in ["AI Analysis", "AI Analysis"]:

    st.subheader(
        tr(
            "প্রাথমিক IPO Analysis",
            "Preliminary IPO Analysis"
        )
    )

    if df.empty:

        st.warning(
            tr(
                "প্রথমে IPO যোগ করুন।",
                "Add an IPO first."
            )
        )

    else:

        chosen = st.selectbox(
            "Select IPO",
            df["IPO Name"].tolist()
        )

        row = df[df["IPO Name"] == chosen].iloc[-1]

        revenue = float(row.get("Revenue (₹ Cr)", 0) or 0)
        pat = float(row.get("PAT (₹ Cr)", 0) or 0)
        debt = float(row.get("Debt (₹ Cr)", 0) or 0)
        gmp = float(row.get("GMP (₹)", 0) or 0)
        sub = float(row.get("Subscription (x)", 0) or 0)

        debt_to_pat = debt / pat if pat > 0 else None

        st.write(
            "**", row["IPO Name"], "** —", row["Segment"]
        )

        a, b, c = st.columns(3)

        a.metric(
            "Revenue (₹ Cr)",
            f"{revenue:,.2f}"
        )

        b.metric(
            "PAT (₹ Cr)",
            f"{pat:,.2f}"
        )

        c.metric(
            "Debt (₹ Cr)",
            f"{debt:,.2f}"
        )

        st.markdown(
            "### " + tr(
                "প্রাথমিক পর্যবেক্ষণ",
                "Initial observations"
            )
        )

        notes = []

        if pat > 0:

            notes.append(
                tr(
                    "প্রদত্ত তথ্য অনুযায়ী PAT positive।",
                    "PAT is positive based on the entered data."
                )
            )

        else:

            notes.append(
                tr(
                    "প্রদত্ত তথ্য অনুযায়ী PAT positive নয়; কারণ যাচাই করুন।",
                    "PAT is not positive based on entered data; investigate the reason."
                )
            )

        if debt_to_pat is not None:

            notes.append(
                f"Debt / PAT: {debt_to_pat:.2f}x"
            )

        else:

            notes.append(
                tr(
                    "PAT শূন্য বা ঋণাত্মক হওয়ায় Debt/PAT অনুপাত গণনা করা যায়নি।",
                    "Debt/PAT cannot be calculated because PAT is zero or negative."
                )
            )

        notes.append(
            tr(
                f"দেওয়া GMP: ₹{gmp:,.2f} (অনানুষ্ঠানিক; নিশ্চিত Listing Price নয়)।",
                f"Entered GMP: ₹{gmp:,.2f} (unofficial; not a guaranteed listing price)."
            )
        )

        notes.append(
            f"Subscription entered: {sub:.2f}x"
        )

        for n in notes:
            st.write("•", n)

        st.warning(
            tr(
                "এটি কেবল ব্যবহারকারীর দেওয়া তথ্যের উপর ভিত্তি করে প্রাথমিক হিসাব। এটি AI-verified research, live data বা Buy/Sell recommendation নয়।",
                "This is a preliminary calculation based only on user-entered data. It is not AI-verified research, live data, or a buy/sell recommendation."
            )
        )


# IMPORT / EXPORT
elif page in ["তথ্য Import / Export", "Import / Export"]:

    st.subheader(
        tr(
            "CSV Import / Export",
            "CSV Import / Export"
        )
    )

    uploaded = st.file_uploader(
        tr(
            "IPO CSV ফাইল Upload করুন",
            "Upload IPO CSV"
        ),
        type=["csv"]
    )

    if uploaded is not None:

        try:

            incoming = pd.read_csv(uploaded)

            required = {"IPO Name", "Segment"}

            if required.issubset(incoming.columns):

                st.session_state.ipo_data = pd.concat(
                    [
                        st.session_state.ipo_data,
                        incoming
                    ],
                    ignore_index=True
                )

                st.success(
                    tr(
                        "CSV তথ্য যোগ হয়েছে।",
                        "CSV data imported."
                    )
                )

            else:

                st.error(
                    "CSV must include at least: IPO Name, Segment"
                )

        except Exception as e:

            st.error(
                f"Could not read CSV: {e}"
            )

    out = st.session_state.ipo_data.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        "Download IPO Database CSV",
        out,
        "ipo_database.csv",
        "text/csv"
    )


# IMPORTANT NOTES
elif page in ["গুরুত্বপূর্ণ নোট", "Important Notes"]:

    st.subheader(
        tr(
            "গুরুত্বপূর্ণ সীমাবদ্ধতা ও নিরাপত্তা",
            "Important limitations and security"
        )
    )

    st.markdown(
        tr(
            """
- এই সংস্করণে Live NSE/BSE feed এখনও সম্পূর্ণভাবে সংযুক্ত হয়নি।
- GMP unofficial; exchange-confirmed data নয়।
- IPO তথ্যের প্রতিটি সংখ্যার সঙ্গে source ও timestamp যোগ করা উচিত।
- AI-কে কখনো কল্পিত subscription, GMP বা financial data তৈরি করতে দেওয়া যাবে না।
- পরিবারের সদস্যদের জন্য প্রকাশের আগে secure login ও access control যোগ করতে হবে।
- API key কখনো app.py ফাইলে বা public repository-তে রাখবেন না।
- IPO-তে মূলধন হারানোর ঝুঁকি আছে; এই অ্যাপ বিনিয়োগ পরামর্শদাতা নয়।
            """,
            """
- Live NSE/BSE feed is not fully integrated yet.
- GMP is unofficial, not exchange-confirmed data.
- Every data point should include its source and timestamp.
- AI must never invent subscription, GMP, or financial data.
- Add secure login and access control before sharing with family.
- Never place API keys in app.py or a public repository.
- IPOs involve risk of capital loss; this app is not an investment adviser.
            """
        )
    )


st.sidebar.caption(
    "Radha Rani Invest AI • Prototype v0.2"
)

st.subheader("📊 Live IPO List")

if st.session_state.live_ipo_data:
    live_df = pd.DataFrame(st.session_state.live_ipo_data)

    display_columns = {
        "companyName": "Company Name",
        "symbol": "Symbol",
        "segment": "Segment",
        "issuePrice": "Price Band",
        "issueStartDate": "Open Date",
        "issueEndDate": "Close Date",
        "noOfTime": "Subscription"
    }

    available_columns = [
        col for col in display_columns
        if col in live_df.columns
    ]

    live_df = live_df[available_columns]
    live_df = live_df.rename(columns=display_columns)

    st.dataframe(live_df, use_container_width=True)

else:
    st.info("প্রথমে Refresh Live IPO Data বাটনে চাপ দিন।")
