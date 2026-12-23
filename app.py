from datetime import date, datetime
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

st.markdown(
    """
    <style>
    /* Main Dashboard Navy-Blue Theme */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(180deg, #071326 0%, #0b1d38 55%, #0f274a 100%) !important;
        color: #f1f5f9 !important;
    }
    [data-testid="stHeader"] {
        background: rgba(7, 19, 38, 0.85) !important;
    }

    /* Fix Top-Left Sidebar Toggle (>>) & Header Buttons */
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

    /* Tabs (All IPOs / Mainboard / SME) High Contrast */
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

    /* Radio & Widget Labels High Contrast */
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] *,
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] label * {
        color: #f1f5f9 !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }

    /* Sidebar Blue Theme & Tab Menu */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1f3a 0%, #102a4c 60%, #163a66 100%) !important;
        color: #f8fafc !important;
        border-right: 1px solid rgba(147, 197, 253, 0.25) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #f1f5f9 !important;
        opacity: 1 !important;
    }
    section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
        background: #17355c !important;
        border: 1px solid #3b82f6 !important;
        color: #ffffff !important;
        border-radius: 10px !important;
    }

    /* Hide radio circles and turn each menu item into a tab */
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

    /* Sidebar Refresh Button */
    section[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        border: 1px solid #93c5fd !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        padding: 10px 14px !important;
    }

    /* Hero + Logo Mark */
    .rr-hero {
        background: linear-gradient(125deg, #0b1320 0%, #13253a 55%, #0f5c56 100%);
        color: #f8fafc;
        padding: 20px 22px;
        border-radius: 18px;
        margin-bottom: 14px;
        border: 1px solid rgba(148, 163, 184, 0.22);
        box-shadow: 0 12px 28px rgba(2, 6, 23, 0.28);
    }
    .rr-logo-wrap {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .rr-logo-mark {
        width: 52px;
        height: 52px;
        border-radius: 15px;
        background: linear-gradient(135deg, #f59e0b 0%, #10b981 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 900;
        color: #0b1320;
        font-size: 1.2rem;
        letter-spacing: -0.03em;
        box-shadow: 0 8px 18px rgba(16, 185, 129, 0.28);
        flex-shrink: 0;
    }
    .rr-pill {
        display: inline-block;
        background: rgba(16, 185, 129, 0.16);
        color: #6ee7b7;
        border: 1px solid rgba(110, 231, 183, 0.35);
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }
    .rr-hero h1 {
        margin: 0 0 4px 0;
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #f8fafc;
        line-height: 1.15;
    }
    .rr-hero p {
        margin: 0;
        color: #cbd5e1;
        font-size: 0.92rem;
    }

    /* Responsive 2x2 Mobile / 4-col Desktop KPI Grid */
    .rr-kpi-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
        margin-bottom: 14px;
    }
    @media (min-width: 768px) {
        .rr-kpi-grid {
            grid-template-columns: repeat(4, minmax(0, 1fr));
        }
    }
    .rr-kpi {
        background: rgba(15, 39, 74, 0.88) !important;
        border: 1px solid rgba(96, 165, 250, 0.25) !important;
        border-left: 4px solid #38bdf8 !important;
        border-radius: 14px;
        padding: 13px 15px;
        box-shadow: 0 6px 16px rgba(2, 6, 23, 0.25);
    }
    .rr-kpi.amber { border-left-color: #f59e0b !important; }
    .rr-kpi.emerald { border-left-color: #10b981 !important; }
    .rr-kpi.slate { border-left-color: #60a5fa !important; }
    .rr-kpi-label {
        font-size: 0.72rem;
        font-weight: 700;
        color: #93c5fd !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .rr-kpi-val {
        font-size: 1.6rem;
        font-weight: 800;
        color: #f8fafc !important;
        line-height: 1.15;
        margin-top: 4px;
    }

    /* Top Pick Cards */
    .rr-card {
        background: rgba(15, 39, 74, 0.88) !important;
        border: 1px solid rgba(96, 165, 250, 0.25) !important;
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 6px 16px rgba(2, 6, 23, 0.22);
        margin-bottom: 10px;
        color: #f8fafc !important;
    }
    .rr-card div {
        color: #f8fafc !important;
    }
    .rr-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
        background: rgba(37, 99, 235, 0.28) !important;
        color: #bfdbfe !important;
        border: 1px solid rgba(147, 197, 253, 0.35);
        margin-bottom: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

COLUMNS = [
    "IPO Name", "Symbol", "Segment", "Exchange",
    "Open Date", "Close Date", "Price Band (₹)",
    "Lot Size", "Issue Size (₹ Cr)", "Revenue (₹ Cr)",
    "PAT (₹ Cr)", "Debt (₹ Cr)", "GMP (₹)",
    "Subscription (x)", "Status", "Updated At"
]

RENAME_MAP = {
    "Company Name": "IPO Name",
    "companyName": "IPO Name",
    "symbol": "Symbol",
    "Type": "Segment",
    "Issue Price": "Price Band (₹)",
    "Price Band": "Price Band (₹)",
    "Issue Size": "Issue Size (₹ Cr)",
    "Subscription": "Subscription (x)",
    "GMP": "GMP (₹)",
    "Revenue": "Revenue (₹ Cr)",
    "PAT": "PAT (₹ Cr)",
    "Debt": "Debt (₹ Cr)"
}


def tr(bn: str, en: str) -> str:
    return bn if st.session_state.get("language", "বাংলা") == "বাংলা" else en


# AUTH HELPERS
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

    # Optional seed admin from Streamlit Secrets (never hardcoded in code)
    admin_user = str(st.secrets.get("ADMIN_USERNAME", "")).strip().lower()
    admin_pass = str(st.secrets.get("ADMIN_PASSWORD", "")).strip()
    if admin_user and admin_pass and admin_user not in users:
        users[admin_user] = {
            "name": "Admin",
            "email": "",
            "role": "admin",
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
            submitted = st.form_submit_button("Login")
            if submitted:
                matched_key = None
                for k, info in users.items():
                    if k == u_in or str(info.get("email", "")).lower() == u_in:
                        matched_key = k
                        break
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
            username = st.text_input("Username (lowercase, e.g. rahul_ipo)").strip().lower()
            email = st.text_input("Email (optional)").strip().lower()
            role = st.selectbox("Access Role", ["member", "viewer"])
            pw1 = st.text_input("Create Password (min 6 chars)", type="password")
            pw2 = st.text_input("Confirm Password", type="password")
            created = st.form_submit_button("Create Account")
            if created:
                if not username or len(username) < 3:
                    st.error("Username অন্তত ৩ অক্ষরের হতে হবে।")
                elif username in users:
                    st.error("এই username ইতিমধ্যে নেওয়া হয়েছে।")
                elif len(pw1) < 6:
                    st.error("Password অন্তত ৬ অক্ষরের হতে হবে।")
                elif pw1 != pw2:
                    st.error("Password দুটি মেলেনি।")
                else:
                    users[username] = {
                        "name": full_name.strip() or username,
                        "email": email,
                        "role": role,
                        "password_hash": hash_password(pw1),
                        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    }
                    save_users(users)
                    st.session_state.auth_user = {
                        "username": username,
                        "name": users[username]["name"],
                        "role": role,
                    }
                    st.success("Account তৈরি হয়েছে! App-এ প্রবেশ করছেন...")
                    st.rerun()


def normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in COLUMNS:
        if col not in out.columns:
            out[col] = None
    return out[COLUMNS]


def parse_upper_price(price_band) -> float:
    if price_band is None or pd.isna(price_band):
        return 0.0
    nums = re.findall(r"\d+(?:\.\d+)?", str(price_band).replace(",", ""))
    return float(nums[-1]) if nums else 0.0


def get_ipo_status(open_date_str, close_date_str) -> str:
    today = date.today()
    od = pd.to_datetime(open_date_str, errors="coerce")
    cd = pd.to_datetime(close_date_str, errors="coerce")
    if pd.isna(od) or pd.isna(cd):
        return "Unknown"
    if today < od.date():
        return "Upcoming"
    if od.date() <= today <= cd.date():
        return "Open"
    return "Closed"


def safe_num(val) -> float:
    n = pd.to_numeric(val, errors="coerce")
    return 0.0 if pd.isna(n) else float(n)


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

    if score >= 75:
        verdict = "🟢 APPLY"
    elif score >= 50:
        verdict = "🟡 WAIT / NEUTRAL"
    else:
        verdict = "🔴 AVOID"

    return score, verdict, gmp_pct, reasons


def make_ipo_report_links(company_name: str, symbol: str = "", exchange: str = "NSE"):
    query = quote_plus(f"{company_name} {symbol} IPO RHP DRHP issue size lot size".strip())
    search_url = f"https://www.google.com/search?q={query}"
    nse_url = "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"
    bse_url = "https://www.bseindia.com/corporates/Forth_Issues.aspx"
    primary_url = bse_url if str(exchange).upper() == "BSE" else nse_url
    return primary_url, search_url


def extract_fields_from_text(text: str) -> dict:
    extracted = {}
    cleaned = re.sub(r"[,\s]+", " ", text)

    m_lot = re.search(r"(?:lot\s*size|market\s*lot)[^\d]{0,20}(\d{1,6})", cleaned, re.I)
    if m_lot:
        extracted["Lot Size"] = int(m_lot.group(1))

    m_issue = re.search(r"(?:issue\s*size|total\s*issue)[^\d]{0,25}(\d+(?:\.\d+)?)\s*(?:cr|crore)", cleaned, re.I)
    if m_issue:
        extracted["Issue Size (₹ Cr)"] = float(m_issue.group(1))

    m_pb = re.search(r"(?:price\s*band|issue\s*price)[^\d]{0,20}(\d+(?:\.\d+)?\s*(?:-|to)\s*\d+(?:\.\d+)?)", cleaned, re.I)
    if m_pb:
        extracted["Price Band (₹)"] = m_pb.group(1)

    for label, col in [
        (r"(?:revenue|total\s*income)", "Revenue (₹ Cr)"),
        (r"(?:pat|profit\s*after\s*tax)", "PAT (₹ Cr)"),
        (r"(?:total\s*debt|borrowings|debt)", "Debt (₹ Cr)")
    ]:
        m = re.search(rf"{label}[^\d-]{{0,25}}(-?\d+(?:\.\d+)?)", cleaned, re.I)
        if m:
            extracted[col] = float(m.group(1))

    return extracted


def parse_uploaded_report(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()

    if name.endswith(".csv"):
        return pd.read_csv(io.BytesIO(raw))
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(raw))
    if name.endswith(".json"):
        data = json.loads(raw.decode("utf-8", errors="ignore"))
        if isinstance(data, list):
            return pd.DataFrame(data)
        if isinstance(data, dict):
            for k in ("data", "records", "ipos"):
                if isinstance(data.get(k), list):
                    return pd.DataFrame(data[k])
        return pd.DataFrame([data])

    text = raw.decode("utf-8", errors="ignore")
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            text = "\n".join(pg.extract_text() or "" for pg in reader.pages)
        except Exception:
            pass

    text = re.sub(r"<[^>]+>", " ", text)
    fields = extract_fields_from_text(text)
    fields["IPO Name"] = uploaded_file.name.rsplit(".", 1)[0]
    return pd.DataFrame([fields])


@st.cache_data(ttl=300)
def get_live_ipo_data():
    session = requests.Session()
    base_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    api_headers = {
        **base_headers,
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"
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
    except Exception:
        pass
    return None


# SESSION STATE INIT
st.session_state.setdefault("language", "বাংলা")
st.session_state.setdefault("live_ipo_data", None)
st.session_state.setdefault("auth_user", None)

# Demo data removed — starts empty until live refresh, upload, or manual add
if "ipo_data" not in st.session_state:
    st.session_state.ipo_data = normalize_df(pd.DataFrame(columns=COLUMNS))

# REQUIRE LOGIN / ACCOUNT CREATION
if st.session_state.auth_user is None:
    render_auth_gate()
    st.stop()


# SIDEBAR
current_user = st.session_state.auth_user
st.sidebar.markdown(
    f"""
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">
        <div style="width:38px;height:38px;border-radius:11px;background:linear-gradient(135deg,#f59e0b,#10b981);display:flex;align-items:center;justify-content:center;font-weight:900;color:#0b1320;">RR</div>
        <div>
            <div style="font-weight:800;font-size:1rem;line-height:1.1;color:#ffffff;">Radha Rani Invest AI</div>
            <div style="font-size:0.74rem;color:#93c5fd;">{current_user['name']} ({current_user['role']})</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.sidebar.button("🚪 Logout"):
    st.session_state.auth_user = None
    st.rerun()

st.session_state.language = st.sidebar.selectbox(
    "Language / ভাষা",
    ["বাংলা", "English"],
    index=0 if st.session_state.language == "বাংলা" else 1
)

page = st.sidebar.radio(
    tr("মেনু ট্যাব", "Menu Tabs"),
    [
        tr("ড্যাশবোর্ড", "Dashboard"),
        "IPO Database",
        tr("নতুন IPO যোগ করুন", "Add IPO"),
        "AI Analysis",
        tr("তথ্য Import / Export", "Import / Export"),
        tr("গুরুত্বপূর্ণ নোট", "Important Notes")
    ]
)

if st.sidebar.button("🔄 Refresh Live IPO Data"):
    with st.spinner("Fetching NSE IPO data..."):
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
            if symbol and (df_curr["Symbol"].astype(str).str.upper() == symbol.upper()).any():
                continue

            seg = "SME" if "sme" in str(ipo.get("segment") or "").lower() else "Mainboard"
            new_row = {
                "IPO Name": name,
                "Symbol": symbol,
                "Segment": seg,
                "Exchange": "NSE",
                "Open Date": ipo.get("issueStartDate", ""),
                "Close Date": ipo.get("issueEndDate", ""),
                "Price Band (₹)": ipo.get("issuePrice", ""),
                "Lot Size": None,
                "Issue Size (₹ Cr)": None,
                "Revenue (₹ Cr)": None,
                "PAT (₹ Cr)": None,
                "Debt (₹ Cr)": None,
                "GMP (₹)": None,
                "Subscription (x)": pd.to_numeric(ipo.get("noOfTime"), errors="coerce"),
                "Status": "NSE Live",
                "Updated At": now_str
            }
            df_curr = pd.concat([df_curr, pd.DataFrame([new_row])], ignore_index=True)
            added += 1

        st.session_state.ipo_data = normalize_df(df_curr)
        st.sidebar.success(f"Live data fetched! {added} new IPO added.")
    else:
        st.sidebar.error(tr("Live data পাওয়া যায়নি।", "Live data unavailable."))


# ENRICHED DF
df = normalize_df(st.session_state.ipo_data)
if not df.empty:
    scores, verdicts, statuses, stars = [], [], [], []
    for _, r in df.iterrows():
        sc, vd, _, _ = calculate_ipo_verdict(
            safe_num(r.get("Revenue (₹ Cr)")),
            safe_num(r.get("PAT (₹ Cr)")),
            safe_num(r.get("Debt (₹ Cr)")),
            safe_num(r.get("GMP (₹)")),
            parse_upper_price(r.get("Price Band (₹)")),
            safe_num(r.get("Subscription (x)"))
        )
        scores.append(sc)
        verdicts.append(vd)
        statuses.append(get_ipo_status(r.get("Open Date"), r.get("Close Date")))
        stars.append(subscription_stars(r.get("Subscription (x)")))

    df["Live Status"] = statuses
    df["Stars"] = stars
    df["Score"] = scores
    df["AI Verdict"] = verdicts


# 1. DASHBOARD (PROFESSIONAL HOME)
if page in ["ড্যাশবোর্ড", "Dashboard"]:
    st.markdown(
        f"""
        <div class="rr-hero">
            <div class="rr-logo-wrap">
                <div class="rr-logo-mark">RR</div>
                <div>
                    <div class="rr-pill">NSE • SME • AI TERMINAL</div>
                    <h1>Radha Rani Invest AI</h1>
                    <p>{tr(
                        "Mainboard ও SME IPO যাচাই, Subscription Star এবং Listing Gain ড্যাশবোর্ড",
                        "Executive workspace for Mainboard & SME IPOs with Subscription Stars"
                    )}</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_ipos = len(df)
    open_cnt = int((df["Live Status"] == "Open").sum()) if "Live Status" in df else 0
    up_cnt = int((df["Live Status"] == "Upcoming").sum()) if "Live Status" in df else 0
    apply_cnt = int((df["AI Verdict"] == "🟢 APPLY").sum()) if "AI Verdict" in df else 0

    st.markdown(
        f"""
        <div class="rr-kpi-grid">
            <div class="rr-kpi slate">
                <div class="rr-kpi-label">{tr("মোট IPO", "Total IPOs")}</div>
                <div class="rr-kpi-val">{total_ipos}</div>
            </div>
            <div class="rr-kpi emerald">
                <div class="rr-kpi-label">Open Now</div>
                <div class="rr-kpi-val">{open_cnt}</div>
            </div>
            <div class="rr-kpi amber">
                <div class="rr-kpi-label">Upcoming</div>
                <div class="rr-kpi-val">{up_cnt}</div>
            </div>
            <div class="rr-kpi">
                <div class="rr-kpi-label">Apply Candidates</div>
                <div class="rr-kpi-val">{apply_cnt}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not df.empty and "Score" in df.columns:
        top_df = df.sort_values(["Score", "Subscription (x)"], ascending=[False, False]).head(3)
        st.markdown(f"**{tr('শীর্ষ স্কোরিং ও সাবস্ক্রাইবড IPO', 'Top Scored & Subscribed IPOs')}**")
        t_cols = st.columns(len(top_df))
        for col, (_, r) in zip(t_cols, top_df.iterrows()):
            col.markdown(
                f"""
                <div class="rr-card">
                    <div class="rr-badge">{r.get('Segment', 'IPO')} • {r.get('Stars', '—')}</div>
                    <div style="font-weight:700;font-size:1rem;color:#f8fafc;">{r.get('IPO Name', '')}</div>
                    <div style="font-size:0.86rem;color:#cbd5e1;margin-top:4px;">
                        Score: <b>{r.get('Score', 0)}/100</b> · Sub: <b>{safe_num(r.get('Subscription (x)')):.1f}x</b> · GMP: ₹{safe_num(r.get('GMP (₹)')):,.0f}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info(tr(
            "এখনো কোনো IPO ডেটা নেই। Sidebar-এর 'Refresh Live IPO Data' চাপুন বা 'নতুন IPO যোগ করুন' থেকে যোগ করুন।",
            "No IPO rows yet. Click 'Refresh Live IPO Data' in the sidebar or add an IPO manually."
        ))

    front_cols = [
        c for c in [
            "IPO Name", "Segment", "Live Status", "Subscription (x)",
            "Stars", "Score", "AI Verdict", "GMP (₹)", "Price Band (₹)",
            "Lot Size", "Open Date", "Close Date"
        ] if c in df.columns
    ]
    rest_cols = [c for c in df.columns if c not in front_cols]
    ordered_cols = front_cols + rest_cols

    tabs = st.tabs(["All IPOs", "Mainboard", "SME"])
    for idx, tab_name in enumerate(["All", "Mainboard", "SME"]):
        with tabs[idx]:
            sub_df = df if tab_name == "All" else df[df["Segment"] == tab_name]
            st_filter = st.radio(
                "Status",
                ["All", "Open", "Upcoming", "Closed"],
                horizontal=True,
                key=f"dash_status_{tab_name}"
            )
            if st_filter != "All" and "Live Status" in sub_df.columns:
                sub_df = sub_df[sub_df["Live Status"] == st_filter]
            st.dataframe(sub_df[ordered_cols], use_container_width=True, hide_index=True)

    st.caption(tr(
        "এটি rule-based ও AI-assisted প্রাথমিক বিশ্লেষণ; SEBI-registered বিনিয়োগ পরামর্শ নয়।",
        "Preliminary rule-based & AI-assisted research only; not SEBI-registered investment advice."
    ))


# 2. IPO DATABASE + PER-IPO REPORT LINK & UPLOAD
elif page == "IPO Database":
    st.subheader("IPO Database")
    segs = st.multiselect("Segment", ["Mainboard", "SME"], default=["Mainboard", "SME"])
    q = st.text_input(tr("কোম্পানি বা Symbol খুঁজুন", "Search company or symbol")).strip().lower()

    view = df[df["Segment"].isin(segs)]
    if q:
        mask_name = view["IPO Name"].astype(str).str.lower().str.contains(q, na=False)
        mask_sym = view["Symbol"].astype(str).str.lower().str.contains(q, na=False)
        view = view[mask_name | mask_sym]

    st.dataframe(view, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader(tr("IPO অনুযায়ী Report Link ও Upload", "Per-IPO Report Link & Upload"))
    if not df.empty:
        sel = st.selectbox(tr("IPO বেছে নিন", "Select IPO"), df["IPO Name"].tolist(), key="rep_sel")
        cur = df[df["IPO Name"] == sel].iloc[-1]
        ex_url, rhp_url = make_ipo_report_links(sel, str(cur.get("Symbol") or ""), str(cur.get("Exchange") or "NSE"))

        l1, l2 = st.columns(2)
        l1.link_button("🌐 Exchange IPO Page", ex_url)
        l2.link_button("📄 RHP / Report Search", rhp_url)

        rep_file = st.file_uploader(
            tr("Report Upload করুন (CSV, XLSX, JSON, PDF, TXT, HTML)", "Upload Report (CSV, XLSX, JSON, PDF, TXT, HTML)"),
            type=["csv", "xlsx", "xls", "json", "pdf", "txt", "html"],
            key="rep_up"
        )
        if rep_file is not None:
            try:
                p_df = parse_uploaded_report(rep_file).rename(columns=RENAME_MAP)
                st.dataframe(p_df, use_container_width=True, hide_index=True)
                if st.button(tr("এই তথ্য IPO Row-তে বসান", "Apply Data to IPO Row"), key="apply_rep"):
                    top = p_df.iloc[0].to_dict()
                    base = normalize_df(st.session_state.ipo_data)
                    row_mask = base["IPO Name"].astype(str) == sel
                    for col in [
                        "Price Band (₹)", "Lot Size", "Issue Size (₹ Cr)",
                        "Revenue (₹ Cr)", "PAT (₹ Cr)", "Debt (₹ Cr)",
                        "GMP (₹)", "Subscription (x)"
                    ]:
                        if col in top and pd.notna(top[col]) and str(top[col]).strip() != "":
                            base.loc[row_mask, col] = top[col]
                    base.loc[row_mask, "Updated At"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                    st.session_state.ipo_data = normalize_df(base)
                    st.success(tr("আপডেট সম্পন্ন হয়েছে!", "Updated successfully!"))
            except Exception as e:
                st.error(f"Could not parse file: {e}")


# 3. ADD NEW IPO
elif page in ["নতুন IPO যোগ করুন", "Add IPO"]:
    st.subheader(tr("নতুন IPO-র তথ্য যোগ করুন", "Add a new IPO"))
    with st.form("add_ipo_form"):
        name = st.text_input(tr("কোম্পানির নাম", "Company Name"))
        symbol = st.text_input("Symbol (optional)").upper()
        segment = st.selectbox("Segment", ["Mainboard", "SME"])
        exchange = st.selectbox("Exchange", ["NSE", "BSE"])
        c1, c2 = st.columns(2)
        with c1:
            od = st.date_input("Open Date", date.today())
            cd = st.date_input("Close Date", date.today())
            pb = st.text_input("Price Band (e.g. 100-110)")
            lot = st.number_input("Lot Size", min_value=0, step=1)
        with c2:
            issue = st.number_input("Issue Size (₹ Cr)", min_value=0.0, step=1.0)
            rev = st.number_input("Revenue (₹ Cr)", min_value=0.0, step=1.0)
            pat = st.number_input("PAT (₹ Cr)", min_value=-100000.0, step=1.0)
            debt = st.number_input("Debt (₹ Cr)", min_value=0.0, step=1.0)
        gmp = st.number_input("GMP (₹) — unofficial", value=0.0, step=1.0)
        sub = st.number_input("Subscription (x)", min_value=0.0, step=0.1)

        if st.form_submit_button(tr("সংরক্ষণ করুন", "Save IPO")):
            if not name.strip():
                st.error(tr("কোম্পানির নাম লিখুন।", "Please enter a company name."))
            else:
                new_row = {
                    "IPO Name": name.strip(),
                    "Symbol": symbol.strip(),
                    "Segment": segment,
                    "Exchange": exchange,
                    "Open Date": str(od),
                    "Close Date": str(cd),
                    "Price Band (₹)": pb,
                    "Lot Size": int(lot),
                    "Issue Size (₹ Cr)": float(issue),
                    "Revenue (₹ Cr)": float(rev),
                    "PAT (₹ Cr)": float(pat),
                    "Debt (₹ Cr)": float(debt),
                    "GMP (₹)": float(gmp),
                    "Subscription (x)": float(sub),
                    "Status": "Manual",
                    "Updated At": datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                st.session_state.ipo_data = normalize_df(
                    pd.concat([st.session_state.ipo_data, pd.DataFrame([new_row])], ignore_index=True)
                )
                st.success(tr("নতুন IPO যোগ হয়েছে!", "IPO added!"))


# 4. AI ANALYSIS (Rule-Based + Gemini AI Analyst with 503 Auto-Retry)
elif page == "AI Analysis":
    st.subheader(tr("IPO Analysis ও Recommendation", "IPO Analysis & Recommendation"))
    if df.empty:
        st.warning(tr("প্রথমে একটি IPO যোগ করুন।", "Add an IPO first."))
    else:
        chosen = st.selectbox("Select IPO", df["IPO Name"].tolist(), key="ai_sel")
        row = df[df["IPO Name"] == chosen].iloc[-1]

        rev = safe_num(row.get("Revenue (₹ Cr)"))
        pat = safe_num(row.get("PAT (₹ Cr)"))
        debt = safe_num(row.get("Debt (₹ Cr)"))
        gmp = safe_num(row.get("GMP (₹)"))
        sub = safe_num(row.get("Subscription (x)"))
        lot = int(safe_num(row.get("Lot Size")))
        up_price = parse_upper_price(row.get("Price Band (₹)"))

        key_fields = ["Price Band (₹)", "Lot Size", "Issue Size (₹ Cr)", "Revenue (₹ Cr)", "PAT (₹ Cr)", "Debt (₹ Cr)", "GMP (₹)", "Subscription (x)"]
        filled = sum(1 for f in key_fields if pd.notna(row.get(f)) and str(row.get(f)).strip() != "")
        completeness = int(filled / len(key_fields) * 100)
        st.caption(f"📊 Data Completeness: **{completeness}%** ({filled}/{len(key_fields)} fields filled) | Stars: **{row.get('Stars', '—')}**")

        m1, m2, m3 = st.columns(3)
        m1.metric("Revenue (₹ Cr)", f"{rev:,.2f}")
        m2.metric("PAT (₹ Cr)", f"{pat:,.2f}")
        m3.metric("Debt (₹ Cr)", f"{debt:,.2f}")

        sc, vd, gmp_pct, reasons = calculate_ipo_verdict(rev, pat, debt, gmp, up_price, sub)
        st.markdown(f"### {vd} — Score: {sc}/100")
        st.write(f"**Unofficial GMP %:** {gmp_pct:.1f}% | **Est. Profit / Lot:** ₹{gmp * lot:,.0f}")
        for x in reasons:
            st.write("•", x)

        st.divider()
        if st.button("🤖 Ask AI Market Analyst (Gemini)"):
            api_key = st.secrets.get("GEMINI_API_KEY", "")
            if not api_key:
                st.error(tr(
                    "Streamlit Secrets-এ GEMINI_API_KEY যোগ করুন।",
                    "Please add GEMINI_API_KEY in Streamlit Secrets."
                ))
            else:
                try:
                    from google import genai
                    client = genai.Client(api_key=api_key)
                    prompt = f"""
Analyze this Indian IPO strictly using the provided data (do not invent missing numbers).
Respond concisely in {"Bengali" if st.session_state.language == "বাংলা" else "English"} with:
1. Key Strengths
2. Key Risks / Missing Data
3. Short Verdict (Apply / Wait / Avoid) with reason.
Note briefly that this is research analysis, not SEBI investment advice.

IPO Name: {chosen}
Segment: {row.get('Segment')}
Price Band: {row.get('Price Band (₹)')}
Lot Size: {lot}
Issue Size (₹ Cr): {safe_num(row.get('Issue Size (₹ Cr)'))}
Revenue (₹ Cr): {rev}
PAT (₹ Cr): {pat}
Debt (₹ Cr): {debt}
Subscription (x): {sub}
GMP (₹ - unofficial): {gmp}
"""
                    resp = None
                    last_err = None
                    with st.spinner("AI analyzing..."):
                        for attempt in range(2):
                            try:
                                resp = client.models.generate_content(
                                    model="gemini-3.5-flash-lite",
                                    contents=prompt
                                )
                                break
                            except Exception as e:
                                last_err = e
                                if "503" in str(e) or "UNAVAILABLE" in str(e):
                                    time.sleep(1.5 * (attempt + 1))
                                    continue
                                raise

                    if resp is not None and getattr(resp, "text", None):
                        st.markdown(resp.text)
                    else:
                        st.warning(tr(
                            "Gemini সার্ভার এই মুহূর্তে ব্যস্ত (503)। নিচের Rule-Based Verdict ব্যবহার করুন বা একটু পরে আবার চেষ্টা করুন।",
                            "Gemini is temporarily busy (503). Rely on the Rule-Based Verdict above or retry shortly."
                        ))
                        if last_err:
                            st.caption(f"Details: {last_err}")
                except Exception as e:
                    st.error(f"AI Error: {e}")

        st.warning(tr(
            "এটি rule-based ও AI-assisted প্রাথমিক বিশ্লেষণ; SEBI-registered বিনিয়োগ পরামর্শ নয়।",
            "Preliminary rule-based & AI-assisted research only; not SEBI-registered investment advice."
        ))


# 5. IMPORT / EXPORT
elif page in ["তথ্য Import / Export", "Import / Export"]:
    st.subheader(tr("CSV / Excel Import ও Export", "CSV / Excel Import & Export"))
    up = st.file_uploader(
        tr("CSV বা Excel ফাইল আপলোড করুন", "Upload CSV or Excel file"),
        type=["csv", "xlsx", "xls"]
    )
    if up is not None:
        try:
            inc = pd.read_excel(up) if up.name.lower().endswith((".xlsx", ".xls")) else pd.read_csv(up)
            inc = inc.rename(columns={k: v for k, v in RENAME_MAP.items() if k in inc.columns})
            if "IPO Name" not in inc.columns:
                st.error("File must contain 'IPO Name' or 'Company Name'.")
            else:
                inc = normalize_df(inc)
                inc["Updated At"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                merged = pd.concat([normalize_df(st.session_state.ipo_data), inc], ignore_index=True)
                merged = merged.drop_duplicates(subset=["IPO Name"], keep="last").reset_index(drop=True)
                st.session_state.ipo_data = merged
                st.success(tr("সফলভাবে আপলোড ও মার্জ হয়েছে!", "Uploaded and merged!"))
                st.dataframe(inc, use_container_width=True, hide_index=True)
        except Exception as e:
            st.error(f"Could not read file: {e}")

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            tr("বর্তমান ডেটাবেস CSV ডাউনলোড", "Download Database (CSV)"),
            normalize_df(st.session_state.ipo_data).to_csv(index=False).encode("utf-8-sig"),
            "ipo_database.csv",
            "text/csv"
        )
    with c2:
        st.download_button(
            tr("ফাঁকা টেমপ্লেট ডাউনলোড", "Download Blank Template (CSV)"),
            pd.DataFrame(columns=COLUMNS).to_csv(index=False).encode("utf-8-sig"),
            "ipo_template.csv",
            "text/csv"
        )


# 6. IMPORTANT NOTES
else:
    st.subheader(tr("গুরুত্বপূর্ণ সীমাবদ্ধতা ও নিরাপত্তা", "Important Limitations & Security"))
    st.markdown(tr(
        "- GMP অনানুষ্ঠানিক; exchange-confirmed ডেটা নয়।\n"
        "- API key কখনো `app.py` বা public repository-তে রাখবেন না।\n"
        "- IPO-তে মূলধন হারানোর ঝুঁকি থাকে; এটি বিনিয়োগ পরামর্শদাতা নয়।",
        "- GMP is unofficial, not exchange-confirmed.\n"
        "- Never place API keys in `app.py` or a public repository.\n"
        "- IPOs involve risk of capital loss; this app is not an investment adviser."
    ))

st.sidebar.caption("Radha Rani Invest AI • v1.8")
