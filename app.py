from datetime import date, datetime
import io, json, re
from urllib.parse import quote_plus
import pandas as pd, requests, streamlit as st

st.set_page_config(page_title="Radha Rani Invest AI", page_icon="🌸", layout="wide")

COLS = [
    "IPO Name", "Symbol", "Segment", "Exchange", "Open Date", "Close Date",
    "Price Band (₹)", "Lot Size", "Issue Size (₹ Cr)", "Revenue (₹ Cr)",
    "PAT (₹ Cr)", "Debt (₹ Cr)", "GMP (₹)", "Subscription (x)", "Status", "Updated At"
]
RENAME = {
    "Company Name": "IPO Name", "companyName": "IPO Name", "symbol": "Symbol",
    "Type": "Segment", "Issue Price": "Price Band (₹)", "Price Band": "Price Band (₹)",
    "Issue Size": "Issue Size (₹ Cr)", "Subscription": "Subscription (x)",
    "GMP": "GMP (₹)", "Revenue": "Revenue (₹ Cr)", "PAT": "PAT (₹ Cr)", "Debt": "Debt (₹ Cr)"
}

tr = lambda bn, en: bn if st.session_state.get("language", "বাংলা") == "বাংলা" else en

def norm(df):
    out = df.copy()
    for c in COLS:
        if c not in out.columns:
            out[c] = None
    return out[COLS]

def upper_price(pb):
    if pb is None or pd.isna(pb): return 0.0
    nums = re.findall(r"\d+(?:\.\d+)?", str(pb).replace(",", ""))
    return float(nums[-1]) if nums else 0.0

def status_from_dates(od_s, cd_s):
    today = date.today()
    od, cd = pd.to_datetime(od_s, errors="coerce"), pd.to_datetime(cd_s, errors="coerce")
    if pd.isna(od) or pd.isna(cd): return "Unknown"
    if today < od.date(): return "Upcoming"
    return "Open" if od.date() <= today <= cd.date() else "Closed"

def verdict_score(rev, pat, debt, gmp, up, sub):
    score, reasons = 0, []
    gmp_pct = (gmp / up * 100) if up > 0 else 0.0
    score += 35 if gmp_pct >= 30 else 20 if gmp_pct >= 15 else 10 if gmp_pct >= 5 else 0
    reasons.append(f"GMP: {gmp_pct:.1f}% (unofficial)")
    score += 25 if sub >= 20 else 15 if sub >= 5 else 8 if sub >= 1.5 else 0
    reasons.append(f"Subscription: {sub:.1f}x")
    margin = (pat / rev * 100) if rev > 0 else 0.0
    score += 20 if (pat > 0 and margin >= 10) else 12 if pat > 0 else 0
    reasons.append(f"PAT: {pat:.2f} Cr | Margin: {margin:.1f}%")
    if pat > 0:
        d_p = debt / pat
        score += 20 if d_p <= 1 else 10 if d_p <= 3 else 0
        reasons.append(f"Debt/PAT: {d_p:.2f}x")
    elif debt == 0:
        score += 20
        reasons.append("Debt-free")
    v = "🟢 APPLY" if score >= 75 else "🟡 WAIT / NEUTRAL" if score >= 50 else "🔴 AVOID"
    return score, v, gmp_pct, reasons

@st.cache_data(ttl=300)
def fetch_nse():
    s = requests.Session()
    bh = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"}
    ah = {**bh, "Accept": "application/json", "Referer": "https://www.nseindia.com/"}
    try:
        s.get("https://www.nseindia.com/", headers=bh, timeout=10)
        r = s.get("https://www.nseindia.com/api/ipo-current-issue", headers=ah, timeout=15)
        r.raise_for_status()
        p = r.json()
        if isinstance(p, list): return p
        if isinstance(p, dict):
            for k in ("data", "ipoList", "records"):
                if isinstance(p.get(k), list): return p[k]
    except Exception:
        pass
    return None

def parse_file(f):
    n, b = f.name.lower(), f.getvalue()
    if n.endswith(".csv"): return pd.read_csv(io.BytesIO(b))
    if n.endswith((".xlsx", ".xls")): return pd.read_excel(io.BytesIO(b))
    if n.endswith(".json"):
        d = json.loads(b.decode("utf-8", errors="ignore"))
        return pd.DataFrame(d if isinstance(d, list) else [d])
    txt = b.decode("utf-8", errors="ignore")
    if n.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            txt = "\n".join(pg.extract_text() or "" for pg in PdfReader(io.BytesIO(b)).pages)
        except Exception:
            pass
    txt = re.sub(r"<[^>]+>", " ", re.sub(r"[,\s]+", " ", txt))
    row = {"IPO Name": f.name.rsplit(".", 1)[0]}
    if m := re.search(r"(?:lot\s*size|market\s*lot)[^\d]{0,20}(\d{1,6})", txt, re.I): row["Lot Size"] = int(m.group(1))
    if m := re.search(r"(?:issue\s*size|total\s*issue)[^\d]{0,25}(\d+(?:\.\d+)?)\s*(?:cr|crore)", txt, re.I): row["Issue Size (₹ Cr)"] = float(m.group(1))
    for pat_lbl, col in [(r"(?:revenue|total\s*income)", "Revenue (₹ Cr)"), (r"(?:pat|profit\s*after\s*tax)", "PAT (₹ Cr)"), (r"(?:total\s*debt|borrowings|debt)", "Debt (₹ Cr)")]:
        if m := re.search(rf"{pat_lbl}[^\d-]{{0,25}}(-?\d+(?:\.\d+)?)", txt, re.I): row[col] = float(m.group(1))
    return pd.DataFrame([row])

st.session_state.setdefault("language", "বাংলা")
st.session_state.setdefault("live_ipo_data", None)
if "ipo_data" not in st.session_state:
    st.session_state.ipo_data = norm(pd.DataFrame([{
        "IPO Name": "Demo Industries Ltd", "Symbol": "DEMO", "Segment": "Mainboard", "Exchange": "NSE",
        "Open Date": "2026-12-01", "Close Date": "2026-12-03", "Price Band (₹)": "100-110",
        "Lot Size": 135, "Issue Size (₹ Cr)": 500.0, "Revenue (₹ Cr)": 800.0, "PAT (₹ Cr)": 55.0,
        "Debt (₹ Cr)": 120.0, "GMP (₹)": 12.0, "Subscription (x)": 8.5, "Status": "Example only",
        "Updated At": datetime.now().strftime("%Y-%m-%d %H:%M")
    }]))

st.sidebar.title("🌸 Radha Rani Invest AI")
st.session_state.language = st.sidebar.selectbox("Language / ভাষা", ["বাংলা", "English"], index=0 if st.session_state.language == "বাংলা" else 1)
page = st.sidebar.radio(tr("মেনু", "Menu"), [tr("ড্যাশবোর্ড", "Dashboard"), "IPO Database", tr("নতুন IPO যোগ করুন", "Add IPO"), "AI Analysis", tr("তথ্য Import / Export", "Import / Export")])

if st.sidebar.button("🔄 Refresh Live IPO Data"):
    live = fetch_nse()
    if live:
        st.session_state.live_ipo_data = live
        curr = norm(st.session_state.ipo_data)
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        added = 0
        for ipo in live:
            if not isinstance(ipo, dict): continue
            sym = str(ipo.get("symbol") or "").strip()
            name = str(ipo.get("companyName") or sym).strip()
            if not name or (sym and (curr["Symbol"].astype(str).str.upper() == sym.upper()).any()): continue
            seg = "SME" if "sme" in str(ipo.get("segment") or "").lower() else "Mainboard"
            curr = pd.concat([curr, pd.DataFrame([{
                "IPO Name": name, "Symbol": sym, "Segment": seg, "Exchange": "NSE",
                "Open Date": ipo.get("issueStartDate", ""), "Close Date": ipo.get("issueEndDate", ""),
                "Price Band (₹)": ipo.get("issuePrice", ""), "Subscription (x)": pd.to_numeric(ipo.get("noOfTime"), errors="coerce"),
                "Status": "NSE Live", "Updated At": now
            }])], ignore_index=True)
            added += 1
        st.session_state.ipo_data = norm(curr)
        st.sidebar.success(f"Fetched! {added} new added.")
    else:
        st.sidebar.error(tr("Live data পাওয়া যায়নি।", "Live data unavailable."))

st.title("🌸 Radha Rani Invest AI")
df = norm(st.session_state.ipo_data)
if not df.empty:
    num = lambda c: pd.to_numeric(df[c], errors="coerce").fillna(0.0)
    res = [verdict_score(r, p, d, g, upper_price(pb), s) for r, p, d, g, pb, s in zip(num("Revenue (₹ Cr)"), num("PAT (₹ Cr)"), num("Debt (₹ Cr)"), num("GMP (₹)"), df["Price Band (₹)"], num("Subscription (x)"))]
    df["Live Status"] = [status_from_dates(o, c) for o, c in zip(df["Open Date"], df["Close Date"])]
    df["Score"] = [x[0] for x in res]
    df["AI Verdict"] = [x[1] for x in res]

if page in ["ড্যাশবোর্ড", "Dashboard"]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(tr("মোট IPO", "Total IPOs"), len(df))
    c2.metric("🟢 Open", int((df["Live Status"] == "Open").sum()) if "Live Status" in df else 0)
    c3.metric("🟡 Upcoming", int((df["Live Status"] == "Upcoming").sum()) if "Live Status" in df else 0)
    c4.metric("✅ Apply", int((df["AI Verdict"] == "🟢 APPLY").sum()) if "AI Verdict" in df else 0)
    tabs = st.tabs(["All IPOs", "Mainboard", "SME"])
    for i, t in enumerate(["All", "Mainboard", "SME"]):
        with tabs[i]:
            sub = df if t == "All" else df[df["Segment"] == t]
            st_f = st.radio("Status", ["All", "Open", "Upcoming", "Closed"], horizontal=True, key=f"f_{t}")
            if st_f != "All": sub = sub[sub["Live Status"] == st_f]
            st.dataframe(sub, use_container_width=True, hide_index=True)

elif page == "IPO Database":
    segs = st.multiselect("Segment", ["Mainboard", "SME"], default=["Mainboard", "SME"])
    q = st.text_input("Search").strip().lower()
    view = df[df["Segment"].isin(segs)]
    if q:
        view = view[view["IPO Name"].astype(str).str.lower().str.contains(q, na=False) | view["Symbol"].astype(str).str.lower().str.contains(q, na=False)]
    st.dataframe(view, use_container_width=True, hide_index=True)
    if not df.empty:
        sel = st.selectbox("Select IPO for Report", df["IPO Name"].tolist())
        row = df[df["IPO Name"] == sel].iloc[-1]
        ex_url = "https://www.bseindia.com/corporates/Forth_Issues.aspx" if str(row["Exchange"]).upper() == "BSE" else "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"
        l1, l2 = st.columns(2)
        l1.link_button("🌐 Exchange Page", ex_url)
        l2.link_button("📄 RHP Search", f"https://www.google.com/search?q={quote_plus(f'{sel} IPO RHP lot size')}")
        up_f = st.file_uploader("Upload IPO Report", type=["csv", "xlsx", "xls", "json", "pdf", "txt", "html"])
        if up_f is not None:
            p_df = parse_file(up_f).rename(columns=RENAME)
            st.dataframe(p_df, use_container_width=True, hide_index=True)
            if st.button("Apply to Row"):
                top = p_df.iloc[0].to_dict()
                base = norm(st.session_state.ipo_data)
                m = base["IPO Name"].astype(str) == sel
                for k, v in top.items():
                    if k in COLS and k != "IPO Name" and pd.notna(v): base.loc[m, k] = v
                base.loc[m, "Updated At"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                st.session_state.ipo_data = norm(base)
                st.success("Updated!")

elif page in ["নতুন IPO যোগ করুন", "Add IPO"]:
    with st.form("add"):
        name = st.text_input("IPO Name")
        seg = st.selectbox("Segment", ["Mainboard", "SME"])
        ex = st.selectbox("Exchange", ["NSE", "BSE"])
        od, cd = st.date_input("Open", date.today()), st.date_input("Close", date.today())
        pb = st.text_input("Price Band", "100-110")
        lot = st.number_input("Lot Size", 0, step=1)
        rev = st.number_input("Revenue (₹ Cr)", 0.0)
        pat = st.number_input("PAT (₹ Cr)", -100000.0)
        debt = st.number_input("Debt (₹ Cr)", 0.0)
        gmp = st.number_input("GMP (₹)", 0.0)
        sub = st.number_input("Subscription (x)", 0.0)
        if st.form_submit_button("Save") and name.strip():
            st.session_state.ipo_data = norm(pd.concat([df, pd.DataFrame([{
                "IPO Name": name.strip(), "Segment": seg, "Exchange": ex, "Open Date": str(od), "Close Date": str(cd),
                "Price Band (₹)": pb, "Lot Size": int(lot), "Revenue (₹ Cr)": rev, "PAT (₹ Cr)": pat, "Debt (₹ Cr)": debt,
                "GMP (₹)": gmp, "Subscription (x)": sub, "Status": "Manual", "Updated At": datetime.now().strftime("%Y-%m-%d %H:%M")
            }])], ignore_index=True))
            st.success("Saved!")

elif page == "AI Analysis" and not df.empty:
    sel = st.selectbox("Select IPO", df["IPO Name"].tolist())
    r = df[df["IPO Name"] == sel].iloc[-1]
    fnum = lambda c: float(pd.to_numeric(r[c], errors="coerce") or 0.0)
    sc, vd, gp, rs = verdict_score(fnum("Revenue (₹ Cr)"), fnum("PAT (₹ Cr)"), fnum("Debt (₹ Cr)"), fnum("GMP (₹)"), upper_price(r["Price Band (₹)"]), fnum("Subscription (x)"))
    st.markdown(f"### {vd} — {sc}/100")
    st.write(f"Est. Profit/Lot (unofficial): ₹{fnum('GMP (₹)') * int(fnum('Lot Size')):,.0f} | GMP %: {gp:.1f}%")
    for x in rs: st.write("•", x)

else:
    up = st.file_uploader("Upload CSV / Excel", type=["csv", "xlsx", "xls"])
    if up is not None:
        inc = (pd.read_excel(up) if up.name.lower().endswith((".xlsx", ".xls")) else pd.read_csv(up)).rename(columns=RENAME)
        if "IPO Name" in inc.columns:
            inc["Updated At"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            st.session_state.ipo_data = norm(pd.concat([df, inc], ignore_index=True)).drop_duplicates(subset=["IPO Name"], keep="last")
            st.success("Merged!")
    st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8-sig"), "ipo_database.csv", "text/csv")
