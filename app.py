from datetime import date, datetime, timedelta
import hashlib
import io
import json
import os
import re
import secrets
import time
from urllib.parse import quote_plus
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="Radha Rani Invest AI",
    page_icon="🌸",
    layout="wide"
)

USERS_FILE = "users.json"
CACHE_FILE = "ipo_cache.json"

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(180deg, #071326 0%, #0b1d38 55%, #0f274a 100%) !important;
        color: #f1f5f9 !important;
    }
    [data-testid="stHeader"] {
        background: rgba(7, 19, 38, 0.85) !important;
    }
    [data-testid="stSidebarCollapseButton"] button,
    [data-testid="stBaseButton-headerNoPadding"],
    header button {
        color: #f8fafc !important;
        background: rgba(30, 58, 138, 0.65) !important;
        border: 1px solid rgba(147, 197, 253, 0.45) !important;
        border-radius: 10px !important;
    }
    [data-testid="stSidebarCollapseButton"] svg,
    header svg {
        fill: #f8fafc !important;
        color: #f8fafc !important;
    }
    .stMarkdown, .stText, label, .stCaption, p, span {
        color: #e2e8f0;
    }
    [data-testid="stAlert"] *,
    [data-testid="stNotification"] * {
        color: #0f172a !important;
        opacity: 1 !important;
        font-weight: 600 !important;
    }
    .stButton > button,
    .stFormSubmitButton > button,
    [data-testid="stBaseButton-secondary"] {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        border: 1px solid #93c5fd !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }
    .stButton > button *,
    .stFormSubmitButton > button * {
        color: #ffffff !important;
    }
    button[role="tab"],
    button[role="tab"] * {
        color: #cbd5e1 !important;
        font-weight: 700 !important;
        opacity: 1 !important;
    }
    button[role="tab"][aria-selected="true"],
    button[role="tab"][aria-selected="true"] * {
        color: #ffffff !important;
        font-weight: 800 !important;
    }
    [data-baseweb="tab-list"] {
        gap: 8px !important;
    }
    [data-baseweb="tab-highlight"] {
        background-color: #38bdf8 !important;
        height: 3px !important;
    }
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] *,
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] label * {
        color: #f1f5f9 !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1f3a 0%, #102a4c 60%, #163a66 100%) !important;
        color: #f8fafc !important;
        border-right: 1px solid rgba(147, 197, 253, 0.25) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #f8fafc !important;
        opacity: 1 !important;
    }
    section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
        background: #17355c !important;
        border: 1px solid #3b82f6 !important;
        color: #ffffff !important;
        border-radius: 10px !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 7px !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label {
        background: rgba(255, 255, 255, 0.09) !important;
        border: 1px solid rgba(147, 197, 253, 0.30) !important;
        border-radius: 11px !important;
        padding: 10px 14px !important;
        margin-bottom: 0 !important;
        font-weight: 600 !important;
        color: #f1f5f9 !important;
        cursor: pointer !important;
        transition: all 0.15s ease;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: rgba(59, 130, 246, 0.28) !important;
        border-color: #60a5fa !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        border-color: #93c5fd !important;
        color: #ffffff !important;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.38) !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        border: 1px solid #93c5fd !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        padding: 10px 14px !important;
    }
    .rr-hero {
        background: linear-gradient(125deg, #0b1320 0%, #13253a 55%, #0f5c56 100%);
        color: #f8fafc;
        padding: 20px 22px;
        border-radius: 18px;
        margin-bottom: 14px;
        border: 1px solid rgba(148, 163, 184, 0.22);
        box-shadow: 0 12px 28px rgba(2, 6, 23, 0.28);
    }
    .rr-logo-wrap { display: flex; align-items: center; gap: 14px; }
    .rr-logo-mark {
        width: 52px; height: 52px; border-radius: 15px;
        background: linear-gradient(135deg, #f59e0b 0%, #10b981 100%);
        display: flex; align-items: center; justify-content: center;
        font-weight: 900; color: #0b1320; font-size: 1.2rem; flex-shrink: 0;
    }
    .rr-pill {
        display: inline-block; background: rgba(16, 185, 129, 0.16); color: #6ee7b7;
        border: 1px solid rgba(110, 231, 183, 0.35); padding: 3px 10px; border-radius: 999px;
        font-size: 0.72rem; font-weight: 700; margin-bottom: 6px;
    }
    .rr-hero h1 { margin: 0 0 4px 0; font-size: 1.65rem; font-weight: 800; color: #f8fafc; }
    .rr-hero p { margin: 0; color: #cbd5e1; font-size: 0.92rem; }
    .rr-kpi-grid {
        display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-bottom: 14px;
    }
    @media (min-width: 768px) { .rr-kpi-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
    .rr-kpi {
        background: rgba(15, 39, 74, 0.88) !important; border: 1px solid rgba(96, 165, 250, 0.25) !important;
        border-left: 4px solid #38bdf8 !important; border-radius: 14px; padding: 13px 15px;
    }
    .rr-kpi.amber { border-left-color: #f59e0b !important; }
    .rr-kpi.emerald { border-left-color: #10b981 !important; }
    .rr-kpi.slate { border-left-color: #60a5fa !important; }
    .rr-kpi-label { font-size: 0.72rem; font-weight: 700; color: #93c5fd !important; text-transform: uppercase; }
    .rr-kpi-val { font-size: 1.6rem; font-weight: 800; color: #f8fafc !important; margin-top: 4px; }
    </style>
    """,
    unsafe_allow_html=True,
)

COLUMNS = [
    "IPO Name", "Symbol", "Segment", "Exchange",
    "Open Date", "Close Date", "Price Band (₹)",
    "Listing Price (₹)", "Listing Gain %",
    "Lot Size", "Issue Size (₹ Cr)", "Revenue (₹ Cr)",
    "PAT (₹ Cr)", "Debt (₹ Cr)", "GMP (₹)",
    "Subscription (x)", "Status", "Source", "Updated At"
]

RENAME_MAP = {
    "Company Name": "IPO Name",
    "companyName": "IPO Name",
    "symbol": "Symbol",
    "Type": "Segment",
    "Issue Price": "Price Band (₹)",
    "Price Band": "Price Band (₹)",
    "Listing Price": "Listing Price (₹)",
    "Issue Size": "Issue Size (₹ Cr)",
    "Subscription": "Subscription (x)",
    "GMP": "GMP (₹)",
    "Revenue": "Revenue (₹ Cr)",
    "PAT": "PAT (₹ Cr)",
    "Debt": "Debt (₹ Cr)"
}


def tr(bn: str, en: str) -> str:
    return bn if st.session_state.get("language", "বাংলা") == "বাংলা" else en


def hash_password(password: str, salt: str | None = None) -> str:
    if salt is None:
        salt = secrets.token_hex(8)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    if not stored_hash or "$" not in stored_hash:
        return False
    salt, expected = stored_hash.split("$", 1)
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return secrets.compare_digest(actual, expected)


def load_users() -> dict:
    users = {}
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    users.update(data)
        except Exception:
            pass
    admin_user = str(st.secrets.get("ADMIN_USERNAME", "")).strip().lower()
    admin_pass = str(st.secrets.get("ADMIN_PASSWORD", "")).strip()
    if admin_user and admin_pass and admin_user not in users:
        users[admin_user] = {
            "name": "Admin", "email": "", "role": "admin",
            "password_hash": hash_password(admin_pass),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
    return users


def save_users(users: dict) -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def render_auth_gate():
    st.markdown(
        """
        <div class="rr-hero">
            <div class="rr-logo-wrap">
                <div class="rr-logo-mark">RR</div>
                <div>
                    <div class="rr-pill">SECURE ACCESS</div>
                    <h1>Radha Rani Invest AI</h1>
                    <p>Login korun ba notun account toiri kore IPO terminal-e dhukun</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    users = load_users()
    tab_login, tab_signup = st.tabs(["🔐 Login", "✨ Create Account"])
    with tab_login:
        with st.form("login_form"):
            u_in = st.text_input("Username / Email").strip().lower()
            p_in = st.text_input("Password", type="password")
            if st.form_submit_button("Login"):
                matched_key = next(
                    (k for k, info in users.items() if k == u_in or str(info.get("email", "")).lower() == u_in),
                    None,
                )
                if matched_key and verify_password(p_in, users[matched_key].get("password_hash", "")):
                    st.session_state.auth_user = {
                        "username": matched_key,
                        "name": users[matched_key].get("name", matched_key),
                        "role": users[matched_key].get("role", "member"),
                    }
                    st.rerun()
                else:
                    st.error("Invalid username/email ba password.")
    with tab_signup:
        with st.form("signup_form"):
            full_name = st.text_input("Full Name")
            username = st.text_input("Username (lowercase)").strip().lower()
            email = st.text_input("Email (optional)").strip().lower()
            role = st.selectbox("Access Role", ["member", "viewer"])
            pw1 = st.text_input("Create Password (min 6 chars)", type="password")
            pw2 = st.text_input("Confirm Password", type="password")
            if st.form_submit_button("Create Account"):
                if not username or len(username) < 3:
                    st.error("Username ontoto 3 okkhorer hote hobe.")
                elif username in users:
                    st.error("Ei username already neoa hoyeche.")
                elif len(pw1) < 6:
                    st.error("Password ontoto 6 okkhorer hote hobe.")
                elif pw1 != pw2:
                    st.error("Password duti meleni.")
                else:
                    users[username] = {
                        "name": full_name.strip() or username,
                        "email": email, "role": role,
                        "password_hash": hash_password(pw1),
                        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    }
                    save_users(users)
                    st.session_state.auth_user = {"username": username, "name": users[username]["name"], "role": role}
                    st.rerun()


def normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in COLUMNS:
        if col not in out.columns:
            out[col] = None
    return out[COLUMNS]


def load_cached_ipos() -> pd.DataFrame:
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and data:
                return normalize_df(pd.DataFrame(data))
        except Exception:
            pass
    return normalize_df(pd.DataFrame(columns=COLUMNS))


def save_cached_ipos(df_in: pd.DataFrame) -> None:
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(normalize_df(df_in).to_dict(orient="records"), f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def safe_num(val) -> float:
    n = pd.to_numeric(val, errors="coerce")
    return 0.0 if pd.isna(n) else float(n)


def extract_first_number(val) -> float:
    if val is None or pd.isna(val):
        return 0.0
    m = re.search(r"-?\d+(?:\.\d+)?", str(val).replace(",", ""))
    return float(m.group(0)) if m else 0.0


def parse_upper_price(price_band) -> float:
    if price_band is None or pd.isna(price_band):
        return 0.0
    nums = re.findall(r"\d+(?:\.\d+)?", str(price_band).replace(",", ""))
    return float(nums[-1]) if nums else 0.0


def clean_name_key(name: str) -> str:
    s = str(name or "").lower()
    s = re.sub(r"\b(ipo|ltd|limited|nse|bse|sme|mainboard|open|upcoming|closed)\b", "", s)
    s = re.sub(r"[^a-z0-9]", "", s)
    return s


def get_ipo_status(open_date_str, close_date_str, fallback_status="") -> str:
    today = date.today()
    od = pd.to_datetime(open_date_str, errors="coerce")
    cd = pd.to_datetime(close_date_str, errors="coerce")
    if pd.isna(od) or pd.isna(cd):
        fb = str(fallback_status).lower()
        if "upcoming" in fb:
            return "Upcoming"
        if "closed" in fb or "past" in fb or "listed" in fb:
            return "Closed"
        if "open" in fb:
            return "Open"
        return "Unknown"
    if today < od.date():
        return "Upcoming"
    if od.date() <= today <= cd.date():
        return "Open"
    return "Closed"


def is_within_30_days(open_date_str, close_date_str, status: str) -> bool:
    """Keep Open IPOs, Upcoming within next/last 30 days, and Closed within last 30 days."""
    today = date.today()
    past_limit = today - timedelta(days=30)
    future_limit = today + timedelta(days=30)

    if status == "Open":
        return True

    od = pd.to_datetime(open_date_str, errors="coerce")
    cd = pd.to_datetime(close_date_str, errors="coerce")

    if status == "Closed":
        if pd.isna(cd):
            return False
        return past_limit <= cd.date() <= today

    if status == "Upcoming":
        if pd.isna(od):
            return True
        return past_limit <= od.date() <= future_limit

    return False


def subscription_stars(sub_val) -> str:
    sub = safe_num(sub_val)
    if sub >= 20:
        return "⭐⭐⭐"
    if sub >= 5:
        return "⭐⭐"
    if sub >= 1.5:
        return "⭐"
    return "—"


def calculate_ipo_verdict(revenue, pat, debt, gmp, upper_price, sub):
    score = 0
    reasons = []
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

    margin = (pat / revenue * 100) if revenue > 0 else 0.0
    if pat > 0 and margin >= 10:
        score += 20
        reasons.append(f"Strong Net Margin ({margin:.1f}%)")
    elif pat > 0:
        score += 12
        reasons.append(f"Profitable (Margin {margin:.1f}%)")
    else:
        reasons.append("Profitability missing or negative (PAT <= 0)")

    if pat > 0:
        d_to_p = debt / pat
        if d_to_p <= 1:
            score += 20
            reasons.append(f"Low/Manageable debt (Debt/PAT: {d_to_p:.2f}x)")
        elif d_to_p <= 3:
            score += 10
            reasons.append(f"Moderate debt (Debt/PAT: {d_to_p:.2f}x)")
        else:
            reasons.append(f"High debt (Debt/PAT: {d_to_p:.2f}x)")
    elif debt == 0 and revenue > 0:
        score += 20
        reasons.append("Debt-free balance sheet")

    verdict = "🟢 APPLY" if score >= 75 else ("🟡 WAIT / NEUTRAL" if score >= 50 else "🔴 AVOID")
    return score, verdict, gmp_pct, reasons


def make_ipo_report_links(company_name: str, symbol: str = "", exchange: str = "NSE"):
    query = quote_plus(f"{company_name} {symbol} IPO listing price RHP DRHP".strip())
    search_url = f"https://www.google.com/search?q={query}"
    nse_url = "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"
    bse_url = "https://www.bseindia.com/corporates/Forth_Issues.aspx"
    return (bse_url if str(exchange).upper() == "BSE" else nse_url), search_url


def fetch_rss_ipo_leads() -> list:
    rss_urls = [
        "https://www.moneycontrol.com/rss/ipo.xml",
        "https://economictimes.indiatimes.com/markets/ipos/rssfeeds/18076646.cms",
    ]
    out = []
    headers = {"User-Agent": "Mozilla/5.0"}
    for url in rss_urls:
        try:
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code != 200:
                continue
            titles = re.findall(r"<title><!\[CDATA\[(.*?)\]\]></title>|<title>(.*?)</title>", r.text, flags=re.S)
            for t1, t2 in titles[:15]:
                title = re.sub(r"\s+", " ", (t1 or t2 or "")).strip()
                if "ipo" in title.lower() and len(title) > 8:
                    out.append({
                        "IPO Name": title[:90],
                        "Segment": "SME" if "sme" in title.lower() else "Mainboard",
                        "Exchange": "NSE/BSE",
                        "Status": "Upcoming",
                        "Source": "RSS Feed",
                    })
        except Exception:
            continue
    return out


@st.cache_data(ttl=300)
def fetch_all_sources_data(sheet_csv_url: str = ""):
    """Fetch & combine Open, Upcoming, Closed, GMP data from all possible public sources."""
    base_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    records = []
    source_stats = {}

    nse_count = 0
    try:
        session = requests.Session()
        api_headers = {
            **base_headers,
            "Accept": "application/json",
            "Referer": "https://www.nseindia.com/market-data/all-upcoming-issues-ipo",
        }
        session.get("https://www.nseindia.com/", headers=base_headers, timeout=10)
        endpoints = [
            ("Open", "https://www.nseindia.com/api/ipo-current-issue"),
            ("Upcoming", "https://www.nseindia.com/api/all-upcoming-issues?category=ipo"),
            ("Closed", "https://www.nseindia.com/api/public-past-issues"),
        ]
        for st_label, url in endpoints:
            try:
                r = session.get(url, headers=api_headers, timeout=15)
                if r.status_code == 200:
                    payload = r.json()
                    items = payload if isinstance(payload, list) else (
                        payload.get("data") or payload.get("ipoList") or payload.get("records") or []
                    )
                    for item in items:
                        if not isinstance(item, dict):
                            continue
                        name = str(item.get("companyName") or item.get("COMPANY_NAME") or item.get("symbol") or "").strip()
                        if not name:
                            continue
                        seg_raw = str(item.get("segment") or item.get("series") or item.get("SERIES") or "").lower()
                        records.append({
                            "IPO Name": name,
                            "Symbol": str(item.get("symbol") or item.get("SYMBOL") or "").strip(),
                            "Segment": "SME" if ("sme" in seg_raw or seg_raw == "sm") else "Mainboard",
                            "Exchange": "NSE",
                            "Open Date": item.get("issueStartDate") or item.get("ipoStartDate") or item.get("openDate") or "",
                            "Close Date": item.get("issueEndDate") or item.get("ipoEndDate") or item.get("closeDate") or "",
                            "Price Band (₹)": item.get("issuePrice") or item.get("priceBand") or item.get("ISSUE_PRICE") or "",
                            "Listing Price (₹)": pd.to_numeric(item.get("listingPrice") or item.get("LISTING_PRICE"), errors="coerce"),
                            "Subscription (x)": pd.to_numeric(item.get("noOfTime") or item.get("subscription"), errors="coerce"),
                            "GMP (₹)": None,
                            "Status": st_label,
                            "Source": "NSE",
                        })
                        nse_count += 1
            except Exception:
                continue
    except Exception:
        pass
    source_stats["NSE"] = nse_count

    ig_count = 0
    try:
        ig_url = "https://www.investorgain.com/report/ipo-gmp-live/331/"
        r = requests.get(ig_url, headers=base_headers, timeout=15)
        if r.status_code == 200:
            tables = pd.read_html(io.StringIO(r.text))
            if tables:
                tdf = tables[0]
                cols_lower = {c: str(c).lower() for c in tdf.columns}
                for _, row in tdf.head(50).iterrows():
                    raw_name = str(row.iloc[0]).strip()
                    if not raw_name or raw_name.lower() == "nan":
                        continue
                    seg = "SME" if "sme" in raw_name.lower() else "Mainboard"
                    status_guess = (
                        "Open" if "open" in raw_name.lower()
                        else ("Closed" if ("close" in raw_name.lower() or "listed" in raw_name.lower() or "lt" in raw_name.lower()) else "Upcoming")
                    )
                    gmp_val = None
                    price_val = ""
                    open_dt = ""
                    close_dt = ""
                    for col, cl in cols_lower.items():
                        val = str(row[col]).strip()
                        if val.lower() in ("nan", "none", ""):
                            continue
                        if "gmp" in cl and gmp_val is None:
                            gmp_val = extract_first_number(val)
                        elif "price" in cl and not price_val:
                            price_val = val
                        elif "open" in cl and not open_dt:
                            open_dt = val
                        elif "close" in cl and not close_dt:
                            close_dt = val
                    records.append({
                        "IPO Name": re.sub(r"\s*(Open|Upcoming|Closed|Listed|SME)\s*", " ", raw_name, flags=re.I).strip(),
                        "Symbol": "",
                        "Segment": seg,
                        "Exchange": "NSE/BSE",
                        "Open Date": open_dt,
                        "Close Date": close_dt,
                        "Price Band (₹)": price_val,
                        "Listing Price (₹)": None,
                        "Subscription (x)": None,
                        "GMP (₹)": gmp_val,
                        "Status": status_guess,
                        "Source": "InvestorGain",
                    })
                    ig_count += 1
    except Exception:
        pass
    source_stats["InvestorGain"] = ig_count

    iw_count = 0
    try:
        iw_url = "https://ipowatch.in/ipo-grey-market-premium-latest-ipo-gmp/"
        r = requests.get(iw_url, headers=base_headers, timeout=15)
        if r.status_code == 200:
            tables = pd.read_html(io.StringIO(r.text))
            if tables:
                tdf = tables[0]
                for _, row in tdf.head(40).iterrows():
                    raw_name = str(row.iloc[0]).strip()
                    if not raw_name or raw_name.lower() == "nan":
                        continue
                    gmp_val = extract_first_number(row.iloc[1]) if len(row) > 1 else None
                    price_val = str(row.iloc[2]).strip() if len(row) > 2 else ""
                    records.append({
                        "IPO Name": raw_name,
                        "Symbol": "",
                        "Segment": "SME" if "sme" in raw_name.lower() else "Mainboard",
                        "Exchange": "NSE/BSE",
                        "Open Date": "",
                        "Close Date": "",
                        "Price Band (₹)": "" if price_val.lower() == "nan" else price_val,
                        "Listing Price (₹)": None,
                        "Subscription (x)": None,
                        "GMP (₹)": gmp_val,
                        "Status": "Upcoming",
                        "Source": "IPOWatch",
                    })
                    iw_count += 1
    except Exception:
        pass
    source_stats["IPOWatch"] = iw_count

    ch_count = 0
    try:
        ch_url = "https://www.chittorgarh.com/report/ipo-in-india-list-main-board-sme/82/"
        r = requests.get(ch_url, headers=base_headers, timeout=15)
        if r.status_code == 200:
            tables = pd.read_html(io.StringIO(r.text))
            if tables:
                tdf = tables[0]
                for _, row in tdf.head(40).iterrows():
                    raw_name = str(row.iloc[0]).strip()
                    if not raw_name or raw_name.lower() == "nan":
                        continue
                    row_txt = str(row.to_dict()).lower()
                    records.append({
                        "IPO Name": raw_name,
                        "Symbol": "",
                        "Segment": "SME" if "sme" in row_txt else "Mainboard",
                        "Exchange": "NSE/BSE",
                        "Open Date": str(row.iloc[1]) if len(row) > 1 else "",
                        "Close Date": str(row.iloc[2]) if len(row) > 2 else "",
                        "Price Band (₹)": str(row.iloc[3]) if len(row) > 3 else "",
                        "Listing Price (₹)": None,
                        "Subscription (x)": None,
                        "GMP (₹)": None,
                        "Status": "Upcoming",
                        "Source": "Chittorgarh",
                    })
                    ch_count += 1
    except Exception:
        pass
    source_stats["Chittorgarh"] = ch_count

    rss_items = fetch_rss_ipo_leads()
    records.extend(rss_items)
    source_stats["RSS"] = len(rss_items)

    gs_count = 0
    if sheet_csv_url and sheet_csv_url.strip().startswith("http"):
        try:
            gdf = pd.read_csv(sheet_csv_url.strip()).rename(columns=RENAME_MAP)
            for _, row in gdf.iterrows():
                name = str(row.get("IPO Name") or "").strip()
                if not name or name.lower() == "nan":
                    continue
                d = row.to_dict()
                d["Source"] = "GoogleSheet"
                records.append(d)
                gs_count += 1
        except Exception:
            pass
    if sheet_csv_url:
        source_stats["GoogleSheet"] = gs_count

    return records, source_stats


def merge_records_into_df(df_curr: pd.DataFrame, incoming: list) -> tuple[pd.DataFrame, int, int]:
    """Smart merge: adds new IPOs and updates GMP/Price/Dates on existing ones."""
    df_work = normalize_df(df_curr)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    added, updated = 0, 0

    existing_keys = {clean_name_key(n): idx for idx, n in enumerate(df_work["IPO Name"].astype(str))}

    for rec in incoming:
        if not isinstance(rec, dict):
            continue
        name = str(rec.get("IPO Name") or "").strip()
        if not name:
            continue
        key = clean_name_key(name)
        if key in existing_keys:
            idx = existing_keys[key]
            changed = False
            for field in ["Symbol", "Open Date", "Close Date", "Price Band (₹)", "Listing Price (₹)", "Subscription (x)", "GMP (₹)", "Lot Size", "Issue Size (₹ Cr)"]:
                new_val = rec.get(field)
                old_val = df_work.at[idx, field]
                if new_val is not None and str(new_val).strip() not in ("", "nan", "None"):
                    if old_val is None or pd.isna(old_val) or str(old_val).strip() in ("", "nan", "None"):
                        df_work.at[idx, field] = new_val
                        changed = True
            if changed:
                old_src = str(df_work.at[idx, "Source"] or "")
                new_src = str(rec.get("Source") or "")
                if new_src and new_src not in old_src:
                    df_work.at[idx, "Source"] = f"{old_src}+{new_src}".strip("+")
                df_work.at[idx, "Updated At"] = now_str
                updated += 1
        else:
            row = {col: rec.get(col) for col in COLUMNS}
            row["Updated At"] = now_str
            df_work = pd.concat([df_work, pd.DataFrame([row])], ignore_index=True)
            existing_keys[key] = len(df_work) - 1
            added += 1

    return normalize_df(df_work), added, updated


st.session_state.setdefault("language", "বাংলা")
st.session_state.setdefault("auth_user", None)
if "ipo_data" not in st.session_state:
    cached = load_cached_ipos()
    if cached.empty:
        records, _ = fetch_all_sources_data(st.session_state.get("gs_url", ""))
        merged, _, _ = merge_records_into_df(cached, records)
        st.session_state.ipo_data = merged
        if not merged.empty:
            save_cached_ipos(merged)
    else:
        st.session_state.ipo_data = cached

if st.session_state.auth_user is None:
    render_auth_gate()
    st.stop()

current_user = st.session_state.auth_user
st.sidebar.markdown(
    f"""
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">
        <div style="width:38px;height:38px;border-radius:11px;background:linear-gradient(135deg,#f59e0b,#10b981);display:flex;align-items:center;justify-content:center;font-weight:900;color:#0b1320;">RR</div>
        <div>
            <div style="font-weight:800;font-size:1rem;color:#ffffff;">Radha Rani Invest AI</div>
            <div style="font-size:0.74rem;color:#93c5fd;">{current_user['name']} ({current_user['role']})</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.sidebar.button("🚪 Logout"):
    st.session_state.auth_user = None
    st.rerun()

st.session_state.language = st.sidebar.selectbox("Language / ভাষা", ["বাংলা", "English"], index=0 if st.session_state.language == "বাংলা" else 1)

page = st.sidebar.radio(
    tr("মেনু ট্যাব", "Menu Tabs"),
    [tr("ড্যাশবোর্ড", "Dashboard"), "IPO Database", tr("নতুন IPO যোগ করুন", "Add IPO"), "AI Analysis", tr("তথ্য Import / Export", "Import / Export"), tr("গুরুত্বপূর্ণ নোট", "Important Notes")]
)

sheet_url = st.sidebar.text_input("Google Sheet CSV Link (Optional)", value=st.session_state.get("gs_url", ""), placeholder="https://docs.google.com/.../pub?output=csv")
st.session_state["gs_url"] = sheet_url

if st.sidebar.button("🔄 Refresh ALL Sources (Live)"):
    st.cache_data.clear()
    with st.spinner("Fetching NSE + InvestorGain + IPOWatch + Chittorgarh + RSS..."):
        records, stats = fetch_all_sources_data(sheet_url)
    if records:
        merged, added, updated = merge_records_into_df(st.session_state.ipo_data, records)
        st.session_state.ipo_data = merged
        save_cached_ipos(merged)
        stat_str = " | ".join([f"{k}: {v}" for k, v in stats.items()])
        st.sidebar.success(f"Done! +{added} new, {updated} updated.\n({stat_str})")
    else:
        st.sidebar.error(tr("কোনো সোর্স থেকেই লাইভ ডেটা পাওয়া যায়নি।", "Could not fetch live data from any source."))

df = normalize_df(st.session_state.ipo_data)
if not df.empty:
    scores, verdicts, statuses, stars, gains, keep_flags = [], [], [], [], [], []
    for _, r in df.iterrows():
        up = parse_upper_price(r.get("Price Band (₹)"))
        lp = safe_num(r.get("Listing Price (₹)"))
        sc, vd, _, _ = calculate_ipo_verdict(
            safe_num(r.get("Revenue (₹ Cr)")), safe_num(r.get("PAT (₹ Cr)")),
            safe_num(r.get("Debt (₹ Cr)")), safe_num(r.get("GMP (₹)")),
            up, safe_num(r.get("Subscription (x)"))
        )
        live_st = get_ipo_status(r.get("Open Date"), r.get("Close Date"), r.get("Status"))
        scores.append(sc)
        verdicts.append(vd)
        statuses.append(live_st)
        stars.append(subscription_stars(r.get("Subscription (x)")))
        gains.append(round(((lp - up) / up) * 100, 1) if up > 0 and lp > 0 else None)
        keep_flags.append(is_within_30_days(r.get("Open Date"), r.get("Close Date"), live_st))
    df["Live Status"] = statuses
    df["Stars"] = stars
    df["Score"] = scores
    df["AI Verdict"] = verdicts
    df["Listing Gain %"] = gains
    df = df[keep_flags].reset_index(drop=True)

if page in ["ড্যাশবোর্ড", "Dashboard"]:
    st.markdown(
        f"""
        <div class="rr-hero">
            <div class="rr-logo-wrap">
                <div class="rr-logo-mark">RR</div>
                <div>
                    <div class="rr-pill">30-DAY WINDOW • GMP • AI TERMINAL</div>
                    <h1>Radha Rani Invest AI</h1>
                    <p>{tr("Open, গত/আগামী ৩০ দিনের Upcoming ও গত ৩০ দিনের Closed IPO ট্র্যাকার", "Open, 30-day Upcoming & last 30-day Closed IPO tracker")}</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    total_ipos = len(df)
    open_cnt = int((df["Live Status"] == "Open").sum()) if "Live Status" in df else 0
    up_cnt = int((df["Live Status"] == "Upcoming").sum()) if "Live Status" in df else 0
    closed_cnt = int((df["Live Status"] == "Closed").sum()) if "Live Status" in df else 0
    st.markdown(
        f"""
        <div class="rr-kpi-grid">
            <div class="rr-kpi slate"><div class="rr-kpi-label">{tr("মোট IPO (৩০ দিন)", "Total IPOs (30d)")}</div><div class="rr-kpi-val">{total_ipos}</div></div>
            <div class="rr-kpi emerald"><div class="rr-kpi-label">Open Now</div><div class="rr-kpi-val">{open_cnt}</div></div>
            <div class="rr-kpi amber"><div class="rr-kpi-label">Upcoming (30d)</div><div class="rr-kpi-val">{up_cnt}</div></div>
            <div class="rr-kpi"><div class="rr-kpi-label">Closed (30d)</div><div class="rr-kpi-val">{closed_cnt}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    front_cols = [c for c in ["IPO Name", "Segment", "Live Status", "Open Date", "Close Date", "Price Band (₹)", "GMP (₹)", "Listing Price (₹)", "Listing Gain %", "Subscription (x)", "Stars", "Score", "AI Verdict", "Source"] if c in df.columns]
    rest_cols = [c for c in df.columns if c not in front_cols]
    tabs = st.tabs(["All IPOs", "Mainboard", "SME"])
    for idx, tab_name in enumerate(["All", "Mainboard", "SME"]):
        with tabs[idx]:
            sub_df = df if tab_name == "All" else df[df["Segment"] == tab_name]
            st_filter = st.radio("Status", ["All", "Open", "Upcoming", "Closed"], horizontal=True, key=f"dash_status_{tab_name}")
            if st_filter != "All" and "Live Status" in sub_df.columns:
                sub_df = sub_df[sub_df["Live Status"] == st_filter]
            st.dataframe(sub_df[front_cols + rest_cols], use_container_width=True, hide_index=True)

elif page == "IPO Database":
    st.subheader("IPO Database (30-Day Window)")
    st.dataframe(df, use_container_width=True, hide_index=True)
    if not df.empty:
        sel = st.selectbox("Select IPO for Listing Price / Links", df["IPO Name"].tolist())
        cur = df[df["IPO Name"] == sel].iloc[-1]
        ex_url, search_url = make_ipo_report_links(sel, str(cur.get("Symbol") or ""), str(cur.get("Exchange") or "NSE"))
        l1, l2 = st.columns(2)
        l1.link_button("🌐 Exchange IPO Page", ex_url)
        l2.link_button("🔍 Listing Price Search", search_url)

elif page in ["নতুন IPO যোগ করুন", "Add IPO"]:
    st.subheader(tr("নতুন IPO বা Closed IPO Listing Price যোগ করুন", "Add IPO or Closed Listing Price"))
    with st.form("add_ipo_form"):
        name = st.text_input(tr("কোম্পানির নাম", "Company Name"))
        symbol = st.text_input("Symbol").upper()
        segment = st.selectbox("Segment", ["Mainboard", "SME"])
        exchange = st.selectbox("Exchange", ["NSE", "BSE"])
        c1, c2 = st.columns(2)
        with c1:
            od = st.date_input("Open Date", date.today())
            cd = st.date_input("Close Date", date.today())
            pb = st.text_input("Price Band (e.g. 100-110)")
            lot = st.number_input("Lot Size", min_value=0, step=1)
        with c2:
            listing_p = st.number_input("Listing Price (₹)", min_value=0.0, step=1.0)
            rev = st.number_input("Revenue (₹ Cr)", min_value=0.0, step=1.0)
            pat = st.number_input("PAT (₹ Cr)", min_value=-100000.0, step=1.0)
            debt = st.number_input("Debt (₹ Cr)", min_value=0.0, step=1.0)
        gmp = st.number_input("GMP (₹)", value=0.0, step=1.0)
        sub = st.number_input("Subscription (x)", min_value=0.0, step=0.1)
        if st.form_submit_button(tr("সংরক্ষণ করুন", "Save IPO")) and name.strip():
            new_row = {
                "IPO Name": name.strip(), "Symbol": symbol.strip(), "Segment": segment, "Exchange": exchange,
                "Open Date": str(od), "Close Date": str(cd), "Price Band (₹)": pb,
                "Listing Price (₹)": float(listing_p) if listing_p > 0 else None,
                "Lot Size": int(lot), "Revenue (₹ Cr)": float(rev), "PAT (₹ Cr)": float(pat),
                "Debt (₹ Cr)": float(debt), "GMP (₹)": float(gmp), "Subscription (x)": float(sub),
                "Status": "Manual", "Source": "Manual", "Updated At": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
            merged, _, _ = merge_records_into_df(st.session_state.ipo_data, [new_row])
            st.session_state.ipo_data = merged
            save_cached_ipos(merged)
            st.success("Saved!")

elif page == "AI Analysis":
    st.subheader("AI Analysis")
    if df.empty:
        st.info("Add or refresh IPO data first.")
    else:
        c_seg, c_st = st.columns(2)
        with c_seg:
            seg_filter = st.radio(
                tr("সেগমেন্ট ফিল্টার", "Segment Filter"),
                ["All", "Mainboard", "SME"],
                horizontal=True,
                key="ai_analysis_seg_filter",
            )
        with c_st:
            st_filter = st.radio(
                tr("স্ট্যাটাস ফিল্টার", "Status Filter"),
                ["All", "Open", "Upcoming", "Closed"],
                horizontal=True,
                key="ai_analysis_status_filter",
            )

        filtered_df = df.copy()
        if seg_filter != "All" and "Segment" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["Segment"] == seg_filter]
        if st_filter != "All" and "Live Status" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["Live Status"] == st_filter]

        if filtered_df.empty:
            st.warning(
                tr(
                    f"'{seg_filter}' / '{st_filter}' ক্যাটাগরিতে কোনো IPO পাওয়া যায়নি।",
                    f"No IPOs found for '{seg_filter}' / '{st_filter}'.",
                )
            )
        else:
            chosen = st.selectbox("Select IPO", filtered_df["IPO Name"].tolist())
            row = filtered_df[filtered_df["IPO Name"] == chosen].iloc[-1]
            sc, vd, gmp_pct, reasons = calculate_ipo_verdict(
                safe_num(row.get("Revenue (₹ Cr)")), safe_num(row.get("PAT (₹ Cr)")),
                safe_num(row.get("Debt (₹ Cr)")), safe_num(row.get("GMP (₹)")),
                parse_upper_price(row.get("Price Band (₹)")), safe_num(row.get("Subscription (x)"))
            )
            st.caption(f"Segment: {row.get('Segment', '—')} | Status: {row.get('Live Status', 'Unknown')}")
            st.markdown(f"### {vd} — Score: {sc}/100 | Stars: {row.get('Stars', '—')}")
            for x in reasons:
                st.write("•", x)
            if st.button("🤖 Ask AI Market Analyst (Gemini)"):
                api_key = st.secrets.get("GEMINI_API_KEY", "")
                if not api_key:
                    st.error("Add GEMINI_API_KEY in Streamlit Secrets.")
                else:
                    try:
                        from google import genai
                        client = genai.Client(api_key=api_key)
                        prompt = f"Analyze IPO {chosen} ({row.get('Segment')}), Status {row.get('Live Status')}, Price Band {row.get('Price Band (₹)')}, GMP ₹{row.get('GMP (₹)')}, Listing Price {row.get('Listing Price (₹)')}, Subscription {row.get('Subscription (x)')}x. Concise Bengali summary, not SEBI advice."
                        models_to_try = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
                        resp = None
                        last_err = None
                        for m_name in models_to_try:
                            for attempt in range(2):
                                try:
                                    resp = client.models.generate_content(
                                        model=m_name,
                                        contents=prompt,
                                    )
                                    break
                                except Exception as e:
                                    last_err = e
                                    err_txt = str(e)
                                    if "404" in err_txt or "NOT_FOUND" in err_txt:
                                        break
                                    if "503" in err_txt or "UNAVAILABLE" in err_txt:
                                        time.sleep(1.5 * (attempt + 1))
                                        continue
                                    raise
                            if resp is not None:
                                break
                        if resp is None and last_err is not None:
                            raise last_err
                        st.markdown(resp.text if resp and getattr(resp, "text", None) else "Gemini temporarily busy (503).")
                    except Exception as e:
                        st.error(f"AI Error: {e}")

elif page in ["তথ্য Import / Export", "Import / Export"]:
    st.subheader("Import / Export")
    up = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
    if up is not None:
        inc = (pd.read_excel(up) if up.name.lower().endswith((".xlsx", ".xls")) else pd.read_csv(up)).rename(columns=RENAME_MAP)
        merged, added, updated = merge_records_into_df(st.session_state.ipo_data, inc.to_dict(orient="records"))
        st.session_state.ipo_data = merged
        save_cached_ipos(merged)
        st.success(f"Merged! +{added} new, {updated} updated.")
    st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8-sig"), "ipo_database_30d.csv", "text/csv")

else:
    st.subheader("Important Notes")
    st.markdown(
        "- **30-Day Window:** Automatically filters to show only Open IPOs, Upcoming IPOs (within 30 days), and Closed IPOs (last 30 days).\n"
        "- **Sources:** NSE India (Open/Upcoming/Closed), InvestorGain (GMP), IPO Watch (GMP backup), Chittorgarh (Mainboard/SME backup), Moneycontrol/ET RSS Feeds, and optional Google Sheet CSV.\n"
        "- Local cache saved in `ipo_cache.json` so data stays visible even if a live source is temporarily blocked.\n"
        "- Preliminary research only; not SEBI-registered investment advice."
    )

st.sidebar.caption("Radha Rani Invest AI • v3.6")
