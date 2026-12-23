import streamlit as st
import pandas as pd
import requests
from datetime import date, datetime

st.set_page_config(
    page_title="Radha Rani Invest AI",
    page_icon="🌸",
    layout="wide"
)

COLUMNS = [
    "IPO Name", "Symbol", "Segment", "Exchange",
    "Open Date", "Close Date", "Price Band (₹)",
    "Lot Size", "Issue Size (₹ Cr)", "Revenue (₹ Cr)",
    "PAT (₹ Cr)", "Debt (₹ Cr)", "GMP (₹)",
    "Subscription (x)", "Status", "Updated At"
]


def tr(bn, en):
    return bn if st.session_state.get("language", "বাংলা") == "বাংলা" else en


def normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in COLUMNS:
        if col not in out.columns:
            out[col] = ""
    return out[COLUMNS]


@st.cache_data(ttl=300)
def get_live_ipo_data():
    session = requests.Session()
    base_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    api_headers = {
        **base_headers,
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.nseindia.com/market-data/all-upcoming-issues-ipo",
    }
    try:
        session.get("https://www.nseindia.com/", headers=base_headers, timeout=10)
        resp = session.get(
            "https://www.nseindia.com/api/ipo-current-issue",
            headers=api_headers,
            timeout=15
        )
        resp.raise_for_status()
        payload = resp.json()
        if isinstance(payload, list):
            return payload
        if isinstance(payload, dict):
            for key in ("data", "ipoList", "records"):
                if isinstance(payload.get(key), list):
                    return payload[key]
        return None
    except Exception:
        return None


if "language" not in st.session_state:
    st.session_state.language = "বাংলা"

if "ipo_data" not in st.session_state:
    st.session_state.ipo_data = normalize_df(pd.DataFrame([{
        "IPO Name": "Demo Industries Ltd",
        "Symbol": "DEMO",
        "Segment": "Mainboard",
        "Exchange": "NSE",
        "Open Date": "2026-12-01",
        "Close Date": "2026-12-03",
        "Price Band (₹)": "100-110",
        "Lot Size": 135,
        "Issue Size (₹ Cr)": 500.0,
        "Revenue (₹ Cr)": 800.0,
        "PAT (₹ Cr)": 55.0,
        "Debt (₹ Cr)": 120.0,
        "GMP (₹)": 12.0,
        "Subscription (x)": 8.5,
        "Status": "Example only",
        "Updated At": datetime.now().strftime("%Y-%m-%d %H:%M")
    }]))

if "live_ipo_data" not in st.session_state:
    st.session_state.live_ipo_data = None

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
        "IPO Database",
        tr("নতুন IPO যোগ করুন", "Add IPO"),
        "AI Analysis",
        tr("তথ্য Import / Export", "Import / Export"),
        tr("গুরুত্বপূর্ণ নোট", "Important Notes"),
    ]
)

if st.sidebar.button("🔄 Refresh Live IPO Data"):
    with st.spinner("Fetching IPO data..."):
        live_data = get_live_ipo_data()

    if live_data:
        st.session_state.live_ipo_data = live_data
        df_curr = normalize_df(st.session_state.ipo_data)
        added = 0
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

        for ipo in live_data:
            if not isinstance(ipo, dict):
                continue
            symbol = str(ipo.get("symbol") or "").strip()
            name = str(ipo.get("companyName") or symbol).strip()
            if not name:
                continue

            exists = False
            if symbol:
                exists = (df_curr["Symbol"].astype(str).str.upper() == symbol.upper()).any()
            if exists:
                continue

            seg_raw = str(ipo.get("segment") or "").lower()
            segment = "SME" if "sme" in seg_raw else "Mainboard"

            new_row = {
                "IPO Name": name,
                "Symbol": symbol,
                "Segment": segment,
                "Exchange": "NSE",
                "Open Date": ipo.get("issueStartDate", ""),
                "Close Date": ipo.get("issueEndDate", ""),
                "Price Band (₹)": ipo.get("issuePrice", ""),
                "Lot Size": 0,
                "Issue Size (₹ Cr)": 0.0,
                "Revenue (₹ Cr)": 0.0,
                "PAT (₹ Cr)": 0.0,
                "Debt (₹ Cr)": 0.0,
                "GMP (₹)": 0.0,
                "Subscription (x)": pd.to_numeric(ipo.get("noOfTime"), errors="coerce") or 0.0,
                "Status": "NSE Live",
                "Updated At": now_str,
            }
            df_curr = pd.concat([df_curr, pd.DataFrame([new_row])], ignore_index=True)
            added += 1

        st.session_state.ipo_data = normalize_df(df_curr)
        st.sidebar.success(f"Live data fetched! {added} new IPO added.")
    else:
        st.sidebar.error(tr("Live data পাওয়া যায়নি।", "Live data unavailable."))

st.title("🌸 Radha Rani Invest AI")
st.caption(tr(
    "Mainboard ও SME IPO গবেষণা, তুলনা এবং Listing Gain পরিকল্পনার জন্য",
    "Research, compare and plan around Mainboard and SME IPOs"
))

df = normalize_df(st.session_state.ipo_data)

if page in ["ড্যাশবোর্ড", "Dashboard"]:
    c1, c2, c3 = st.columns(3)
    c1.metric(tr("মোট IPO রেকর্ড", "IPO records"), len(df))
    c2.metric("Mainboard", int((df["Segment"] == "Mainboard").sum()))
    c3.metric("SME", int((df["Segment"] == "SME").sum()))

    st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("📊 Live IPO List")
    if st.session_state.live_ipo_data:
        live_df = pd.DataFrame(st.session_state.live_ipo_data)
        cols = {
            "companyName": "Company Name",
            "symbol": "Symbol",
            "segment": "Segment",
            "issuePrice": "Price Band",
            "issueStartDate": "Open Date",
            "issueEndDate": "Close Date",
            "noOfTime": "Subscription",
        }
        keep = [k for k in cols if k in live_df.columns]
        st.dataframe(live_df[keep].rename(columns=cols), use_container_width=True, hide_index=True)
    else:
        st.info(tr("প্রথমে Refresh Live IPO Data বাটনে চাপ দিন।", "Press Refresh Live IPO Data first."))

elif page == "IPO Database":
    seg_filter = st.multiselect("Segment", ["Mainboard", "SME"], default=["Mainboard", "SME"])
    search = st.text_input(tr("কোম্পানি বা Symbol খুঁজুন", "Search company or symbol")).strip().lower()
    view = df[df["Segment"].isin(seg_filter)]
    if search:
        view = view[
            view["IPO Name"].astype(str).str.lower().str.contains(search, na=False)
            | view["Symbol"].astype(str).str.lower().str.contains(search, na=False)
        ]
    st.dataframe(view, use_container_width=True, hide_index=True)

elif page in ["নতুন IPO যোগ করুন", "Add IPO"]:
    with st.form("add_ipo"):
        name = st.text_input(tr("কোম্পানির নাম", "IPO / Company name"))
        symbol = st.text_input("Symbol (optional)").upper()
        segment = st.selectbox("Segment", ["Mainboard", "SME"])
        exchange = st.selectbox("Exchange", ["NSE", "BSE"])
        col1, col2 = st.columns(2)
        with col1:
            open_date = st.date_input(tr("খোলার তারিখ", "Open date"), value=date.today())
            close_date = st.date_input(tr("বন্ধের তারিখ", "Close date"), value=date.today())
            price_band = st.text_input("Price Band (e.g. 100-110)")
            lot_size = st.number_input("Lot Size", min_value=0, step=1)
        with col2:
            issue_size = st.number_input("Issue Size (₹ Cr)", min_value=0.0, step=1.0)
            revenue = st.number_input("Revenue (₹ Cr)", min_value=0.0, step=1.0)
            pat = st.number_input("PAT (₹ Cr)", min_value=-100000.0, step=1.0)
            debt = st.number_input("Debt (₹ Cr)", min_value=0.0, step=1.0)
        gmp = st.number_input("GMP (₹) — unofficial", value=0.0, step=1.0)
        subscription = st.number_input("Subscription (x)", min_value=0.0, step=0.1)

        if st.form_submit_button(tr("IPO সংরক্ষণ করুন", "Save IPO")):
            if not name.strip():
                st.error(tr("কোম্পানির নাম লিখুন।", "Please enter a company name."))
            else:
                row = {
                    "IPO Name": name.strip(),
                    "Symbol": symbol.strip(),
                    "Segment": segment,
                    "Exchange": exchange,
                    "Open Date": str(open_date),
                    "Close Date": str(close_date),
                    "Price Band (₹)": price_band,
                    "Lot Size": int(lot_size),
                    "Issue Size (₹ Cr)": float(issue_size),
                    "Revenue (₹ Cr)": float(revenue),
                    "PAT (₹ Cr)": float(pat),
                    "Debt (₹ Cr)": float(debt),
                    "GMP (₹)": float(gmp),
                    "Subscription (x)": float(subscription),
                    "Status": "Manually entered",
                    "Updated At": datetime.now().strftime("%Y-%m-%d %H:%M"),
                }
                st.session_state.ipo_data = normalize_df(
                    pd.concat([df, pd.DataFrame([row])], ignore_index=True)
                )
                st.success(tr("তথ্য যোগ হয়েছে।", "IPO record added."))

elif page == "AI Analysis":
    if df.empty:
        st.warning(tr("প্রথমে IPO যোগ করুন।", "Add an IPO first."))
    else:
        chosen = st.selectbox("Select IPO", df["IPO Name"].tolist())
        row = df[df["IPO Name"] == chosen].iloc[-1]
        revenue = pd.to_numeric(row["Revenue (₹ Cr)"], errors="coerce") or 0.0
        pat = pd.to_numeric(row["PAT (₹ Cr)"], errors="coerce") or 0.0
        debt = pd.to_numeric(row["Debt (₹ Cr)"], errors="coerce") or 0.0
        gmp = pd.to_numeric(row["GMP (₹)"], errors="coerce") or 0.0
        sub = pd.to_numeric(row["Subscription (x)"], errors="coerce") or 0.0

        a, b, c = st.columns(3)
        a.metric("Revenue (₹ Cr)", f"{revenue:,.2f}")
        b.metric("PAT (₹ Cr)", f"{pat:,.2f}")
        c.metric("Debt (₹ Cr)", f"{debt:,.2f}")

        if revenue > 0:
            st.write(f"• Net Margin: {(pat / revenue) * 100:.2f}%")
        if pat > 0:
            st.write(f"• Debt / PAT: {debt / pat:.2f}x")
        else:
            st.write(tr("• PAT শূন্য বা ঋণাত্মক; Debt/PAT গণনা করা যায়নি।", "• PAT <= 0; Debt/PAT N/A."))
        st.write(f"• Unofficial GMP: ₹{gmp:,.2f} | Subscription: {sub:.2f}x")
        st.warning(tr(
            "এটি কেবল প্রাথমিক হিসাব; বিনিয়োগ পরামর্শ নয়।",
            "Preliminary calculation only; not financial advice."
        ))

elif page in ["তথ্য Import / Export", "Import / Export"]:
    uploaded = st.file_uploader("Upload IPO CSV", type=["csv"])
    if uploaded is not None:
        try:
            incoming = pd.read_csv(uploaded)
            if {"IPO Name", "Segment"}.issubset(incoming.columns):
                incoming["Updated At"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                st.session_state.ipo_data = normalize_df(
                    pd.concat([df, incoming], ignore_index=True)
                )
                st.success(tr("CSV তথ্য যোগ হয়েছে।", "CSV data imported."))
            else:
                st.error("CSV must include at least: IPO Name, Segment")
        except Exception as e:
            st.error(f"Could not read CSV: {e}")

    out = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Download IPO Database CSV", out, "ipo_database.csv", "text/csv")

else:
    st.markdown(tr(
        "- GMP অনানুষ্ঠানিক।\n- প্রতিটি সংখ্যার উৎস ও সময় রাখুন।\n- IPO-তে ঝুঁকি আছে; এটি SEBI-registered পরামর্শ নয়।",
        "- GMP is unofficial.\n- Track source & timestamp for every figure.\n- IPOs carry capital risk; not investment advice."
    ))

st.sidebar.caption("Radha Rani Invest AI • Prototype v0.3")
