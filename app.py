from datetime import date, datetime
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="Radha Rani Invest AI", page_icon="🌸", layout="wide"
)

COLUMNS = [
    "IPO Name",
    "Symbol",
    "Segment",
    "Exchange",
    "Open Date",
    "Close Date",
    "Price Band (₹)",
    "Lot Size",
    "Issue Size (₹ Cr)",
    "Revenue (₹ Cr)",
    "PAT (₹ Cr)",
    "Debt (₹ Cr)",
    "GMP (₹)",
    "Subscription (x)",
    "Status",
    "Updated At",
]


def tr(bn, en):
  return bn if st.session_state.get("language", "বাংলা") == "বাংলা" else en


def normalize_df(df: pd.DataFrame) -> pd.DataFrame:
  out = df.copy()
  for col in COLUMNS:
    if col not in out.columns:
      out[col] = ""
  return out[COLUMNS]


def parse_upper_price(price_band: str) -> float:
  if not price_band:
    return 0.0
  parts = [
      p.strip() for p in str(price_band).replace("₹", "").split("-") if p.strip()
  ]
  if not parts:
    return 0.0
  try:
    return float(parts[-1])
  except ValueError:
    return 0.0


def get_ipo_status(open_date_str: str, close_date_str: str) -> str:
  today = date.today()
  try:
    od = pd.to_datetime(open_date_str, errors="coerce")
    cd = pd.to_datetime(close_date_str, errors="coerce")
    if pd.isna(od) or pd.isna(cd):
      return "Unknown"
    if today < od.date():
      return "Upcoming"
    if od.date() <= today <= cd.date():
      return "Open"
    return "Closed"
  except Exception:
    return "Unknown"


def calculate_ipo_verdict(revenue, pat, debt, gmp, upper_price, sub):
  score = 0
  reasons = []

  # 1. GMP % (Unofficial) - max 35 pts
  gmp_pct = (gmp / upper_price * 100) if upper_price > 0 else 0.0
  if gmp_pct >= 30:
    score += 35
    reasons.append(f"Strong unofficial GMP ({gmp_pct:.1f}%)")
  elif gmp_pct >= 15:
    score += 20
    reasons.append(f"Moderate GMP ({gmp_pct:.1f}%)")
  elif gmp_pct >= 5:
    score += 10
    reasons.append(f"Low GMP ({gmp_pct:.1f}%)")
  else:
    reasons.append(f"Very weak/no GMP ({gmp_pct:.1f}%)")

  # 2. Subscription - max 25 pts
  if sub >= 20:
    score += 25
    reasons.append(f"High demand ({sub:.1f}x subscribed)")
  elif sub >= 5:
    score += 15
    reasons.append(f"Good subscription ({sub:.1f}x)")
  elif sub >= 1.5:
    score += 8
    reasons.append(f"Average subscription ({sub:.1f}x)")
  else:
    reasons.append(f"Low subscription ({sub:.1f}x)")

  # 3. Profitability (PAT & Margin) - max 20 pts
  margin = (pat / revenue * 100) if revenue > 0 else 0.0
  if pat > 0 and margin >= 10:
    score += 20
    reasons.append(f"Strong Net Margin ({margin:.1f}%)")
  elif pat > 0:
    score += 12
    reasons.append(f"Profitable (Margin {margin:.1f}%)")
  else:
    reasons.append("Company is not profitable (PAT <= 0)")

  # 4. Debt Safety - max 20 pts
  if pat > 0:
    d_to_p = debt / pat
    if d_to_p <= 1:
      score += 20
      reasons.append(f"Low/Manageable debt (Debt/PAT: {d_to_p:.2f}x)")
    elif d_to_p <= 3:
      score += 10
      reasons.append(f"Moderate debt level (Debt/PAT: {d_to_p:.2f}x)")
    else:
      reasons.append(f"High debt (Debt/PAT: {d_to_p:.2f}x)")
  elif debt == 0:
    score += 20
    reasons.append("Debt-free balance sheet")

  # Final Verdict
  if score >= 75:
    verdict = "🟢 APPLY"
  elif score >= 50:
    verdict = "🟡 WAIT / NEUTRAL"
  else:
    verdict = "🔴 AVOID"

  return score, verdict, gmp_pct, reasons


@st.cache_data(ttl=300)
def get_live_ipo_data():
  session = requests.Session()
  base_headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
      ),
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
        timeout=15,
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


# SESSION STATE
if "language" not in st.session_state:
  st.session_state.language = "বাংলা"

if "ipo_data" not in st.session_state:
  st.session_state.ipo_data = normalize_df(
      pd.DataFrame([{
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
          "Updated At": datetime.now().strftime("%Y-%m-%d %H:%M"),
      }])
  )

if "live_ipo_data" not in st.session_state:
  st.session_state.live_ipo_data = None


# SIDEBAR
st.sidebar.title("🌸 Radha Rani Invest AI")
st.session_state.language = st.sidebar.selectbox(
    "Language / ভাষা",
    ["বাংলা", "English"],
    index=0 if st.session_state.language == "বাংলা" else 1,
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
    ],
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
        exists = (
            df_curr["Symbol"].astype(str).str.upper() == symbol.upper()
        ).any()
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
          "Subscription (x)": (
              pd.to_numeric(ipo.get("noOfTime"), errors="coerce") or 0.0
          ),
          "Status": "NSE Live",
          "Updated At": now_str,
      }
      df_curr = pd.concat([df_curr, pd.DataFrame([new_row])], ignore_index=True)
      added += 1

    st.session_state.ipo_data = normalize_df(df_curr)
    st.sidebar.success(f"Live data fetched! {added} new IPO added.")
  else:
    st.sidebar.error(tr("Live data পাওয়া যায়নি।", "Live data unavailable."))


# MAIN HEADER
st.title("🌸 Radha Rani Invest AI")
st.caption(
    tr(
        "Mainboard ও SME IPO গবেষণা, তুলনা এবং Listing Gain পরিকল্পনার জন্য",
        "Research, compare and plan around Mainboard and SME IPOs",
    )
)

df = normalize_df(st.session_state.ipo_data)

# Pre-compute Verdict & Live Timeline Status for all rows
if not df.empty:
  verdicts = []
  scores = []
  timeline_statuses = []
  for _, r in df.iterrows():
    up = parse_upper_price(r.get("Price Band (₹)", ""))
    rev = pd.to_numeric(r.get("Revenue (₹ Cr)"), errors="coerce") or 0.0
    pat = pd.to_numeric(r.get("PAT (₹ Cr)"), errors="coerce") or 0.0
    dbt = pd.to_numeric(r.get("Debt (₹ Cr)"), errors="coerce") or 0.0
    gmp = pd.to_numeric(r.get("GMP (₹)"), errors="coerce") or 0.0
    sub = pd.to_numeric(r.get("Subscription (x)"), errors="coerce") or 0.0
    sc, vd, _, _ = calculate_ipo_verdict(rev, pat, dbt, gmp, up, sub)
    scores.append(sc)
    verdicts.append(vd)
    timeline_statuses.append(
        get_ipo_status(r.get("Open Date", ""), r.get("Close Date", ""))
    )

  df["Live Status"] = timeline_statuses
  df["Score"] = scores
  df["AI Verdict"] = verdicts


# DASHBOARD
if page in ["ড্যাশবোর্ড", "Dashboard"]:
  st.subheader(tr("আপনার IPO Dashboard", "Your IPO Dashboard"))

  open_count = (
      int((df["Live Status"] == "Open").sum())
      if "Live Status" in df.columns
      else 0
  )
  upcoming_count = (
      int((df["Live Status"] == "Upcoming").sum())
      if "Live Status" in df.columns
      else 0
  )
  apply_count = (
      int((df["AI Verdict"] == "🟢 APPLY").sum())
      if "AI Verdict" in df.columns
      else 0
  )

  c1, c2, c3, c4 = st.columns(4)
  c1.metric(tr("মোট IPO", "Total IPOs"), len(df))
  c2.metric("🟢 Open Now", open_count)
  c3.metric("🟡 Upcoming", upcoming_count)
  c4.metric("✅ Apply Candidates", apply_count)

  seg_tabs = st.tabs(["All IPOs", "Mainboard", "SME"])
  for idx, tab_name in enumerate(["All", "Mainboard", "SME"]):
    with seg_tabs[idx]:
      sub_df = df if tab_name == "All" else df[df["Segment"] == tab_name]
      status_filter = st.radio(
          "Status",
          ["All", "Open", "Upcoming", "Closed"],
          horizontal=True,
          key=f"status_{tab_name}",
      )
      if status_filter != "All" and "Live Status" in sub_df.columns:
        sub_df = sub_df[sub_df["Live Status"] == status_filter]
      st.dataframe(sub_df, use_container_width=True, hide_index=True)

  st.subheader("📊 Live NSE IPO List")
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
    st.dataframe(
        live_df[keep].rename(columns=cols),
        use_container_width=True,
        hide_index=True,
    )
  else:
    st.info(
        tr(
            "প্রথমে Refresh Live IPO Data বাটনে চাপ দিন।",
            "Press Refresh Live IPO Data first.",
        )
    )


# IPO DATABASE
elif page == "IPO Database":
  st.subheader("IPO Database")
  seg_filter = st.multiselect(
      "Segment", ["Mainboard", "SME"], default=["Mainboard", "SME"]
  )
  search = (
      st.text_input(
          tr("কোম্পানি বা Symbol খুঁজুন", "Search company or symbol")
      )
      .strip()
      .lower()
  )
  view = df[df["Segment"].isin(seg_filter)]
  if search:
    view = view[
        view["IPO Name"].astype(str).str.lower().str.contains(search, na=False)
        | view["Symbol"].astype(str).str.lower().str.contains(search, na=False)
    ]
  st.dataframe(view, use_container_width=True, hide_index=True)


# ADD NEW IPO
elif page in ["নতুন IPO যোগ করুন", "Add IPO"]:
  st.subheader(tr("নতুন IPO-র তথ্য যোগ করুন", "Add a new IPO"))
  with st.form("add_ipo"):
    name = st.text_input(tr("কোম্পানির নাম", "IPO / Company name"))
    symbol = st.text_input("Symbol (optional)").upper()
    segment = st.selectbox("Segment", ["Mainboard", "SME"])
    exchange = st.selectbox("Exchange", ["NSE", "BSE"])
    col1, col2 = st.columns(2)
    with col1:
      open_date = st.date_input(tr("খোলার তারিখ", "Open date"), value=date.today())
      close_date = st.date_input(
          tr("বন্ধের তারিখ", "Close date"), value=date.today()
      )
      price_band = st.text_input("Price Band (e.g. 100-110)")
      lot_size = st.number_input("Lot Size (shares)", min_value=0, step=1)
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
            pd.concat(
                [st.session_state.ipo_data, pd.DataFrame([row])],
                ignore_index=True,
            )
        )
        st.success(tr("তথ্য যোগ হয়েছে।", "IPO record added."))


# AI ANALYSIS
elif page == "AI Analysis":
  st.subheader(
      tr("প্রাথমিক IPO Analysis ও Recommendation", "IPO Analysis & Recommendation")
  )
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
    lot_size = int(pd.to_numeric(row["Lot Size"], errors="coerce") or 0)
    upper_price = parse_upper_price(row.get("Price Band (₹)", ""))

    a, b, c = st.columns(3)
    a.metric("Revenue (₹ Cr)", f"{revenue:,.2f}")
    b.metric("PAT (₹ Cr)", f"{pat:,.2f}")
    c.metric("Debt (₹ Cr)", f"{debt:,.2f}")

    score, verdict, gmp_pct, reasons = calculate_ipo_verdict(
        revenue=revenue,
        pat=pat,
        debt=debt,
        gmp=gmp,
        upper_price=upper_price,
        sub=sub,
    )

    st.markdown(f"### {verdict} — Score: {score}/100")
    est_profit = gmp * lot_size
    st.write(
        f"**Estimated GMP % (unofficial):** {gmp_pct:.1f}% | **Est. Profit /"
        f" Lot:** ₹{est_profit:,.0f}"
    )

    for r in reasons:
      st.write("•", r)

    st.warning(
        tr(
            "এটি rule-based প্রাথমিক হিসাব; SEBI-registered বিনিয়োগ পরামর্শ নয়।",
            "Rule-based preliminary calculation only; not SEBI-registered"
            " investment advice.",
        )
    )


# IMPORT / EXPORT
elif page in ["তথ্য Import / Export", "Import / Export"]:
  st.subheader("CSV Import / Export")
  uploaded = st.file_uploader("Upload IPO CSV", type=["csv"])
  if uploaded is not None:
    try:
      incoming = pd.read_csv(uploaded)
      if {"IPO Name", "Segment"}.issubset(incoming.columns):
        incoming["Updated At"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        st.session_state.ipo_data = normalize_df(
            pd.concat([st.session_state.ipo_data, incoming], ignore_index=True)
        )
        st.success(tr("CSV তথ্য যোগ হয়েছে।", "CSV data imported."))
      else:
        st.error("CSV must include at least: IPO Name, Segment")
    except Exception as e:
      st.error(f"Could not read CSV: {e}")

  out = normalize_df(st.session_state.ipo_data).to_csv(index=False).encode("utf-8-sig")
  st.download_button(
      "Download IPO Database CSV", out, "ipo_database.csv", "text/csv"
  )


# IMPORTANT NOTES
else:
  st.subheader(
      tr("গুরুত্বপূর্ণ সীমাবদ্ধতা ও নিরাপত্তা", "Important limitations and security")
  )
  st.markdown(
      tr(
          "- GMP অনানুষ্ঠানিক; exchange-confirmed data নয়।\n- প্রতিটি সংখ্যার উৎস ও সময়"
          " রাখুন।\n- IPO-তে ঝুঁকি আছে; এটি বিনিয়োগ পরামর্শদাতা নয়।",
          "- GMP is unofficial, not exchange-confirmed.\n- Track source &"
          " timestamp for every figure.\n- IPOs carry capital risk; not"
          " investment advice.",
      )
  )

st.sidebar.caption("Radha Rani Invest AI • Prototype v0.4")
