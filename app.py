import os, io, csv, json, hashlib, base64, threading, time
from datetime import date, datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text, inspect, MetaData, Table as SQLAlchemyTable, Column, Integer, Text
from sqlalchemy.engine import Engine
from werkzeug.security import generate_password_hash, check_password_hash
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as PDFImage

APP_BUILD = "2026.12.15-v14-performance-optimization"
APP_BUILD_VERSION = "2026.12.15-v14-performance-optimization"
BASE = Path(__file__).resolve().parent
SIZES = ["M", "L", "XL", "XXL"]
REFERENCES = ["AGENT", "DIRECT", "CHAIN STORE", "EXPORTER"]

st.set_page_config(page_title="SHUBHVASTRA | Order Management", page_icon="🧵", layout="wide", initial_sidebar_state="expanded")

CSS = """
<style>
[data-testid="stDataFrame"] [role="gridcell"], [data-testid="stDataFrame"] [role="columnheader"] {justify-content:center!important;text-align:center!important}

:root{--navy:#132b4a;--blue:#1769aa;--blue2:#eaf3fb;--line:#dfe6ef;--muted:#64748b}
.stApp{background:#f3f6fa;color:#1d2a3b}.block-container{padding-top:1.35rem;max-width:1500px}
/* Keep Streamlit header available for native sidebar controls. */
header[data-testid="stHeader"]{display:flex!important;visibility:visible!important;height:3.25rem!important;background:transparent!important;z-index:99999!important;pointer-events:auto!important}
header[data-testid="stHeader"] [data-testid="stToolbar"]{display:flex!important;visibility:visible!important;background:transparent!important;pointer-events:auto!important}
header[data-testid="stHeader"] [data-testid="stToolbar"] [data-testid="stToolbarActions"],
header[data-testid="stHeader"] [data-testid="stToolbar"] a,
header[data-testid="stHeader"] [data-testid="stToolbar"] button:not([data-testid="collapsedControl"]){display:none!important;visibility:hidden!important}
@media(min-width:801px){
 header[data-testid="stHeader"] [data-testid="collapsedControl"],
 header[data-testid="stHeader"] button[data-testid="collapsedControl"],
 [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"],
 [data-testid="stSidebar"] button[kind="header"]{display:none!important;visibility:hidden!important;opacity:0!important;pointer-events:none!important}
}
#MainMenu, [data-testid="stAppDeployButton"], [data-testid="stStatusWidget"], [data-testid="stDecoration"]{display:none!important;visibility:hidden!important}
/* Consistent professional page surface and spacing. */
[data-testid="stMainBlockContainer"]{padding-bottom:2.5rem!important}
[data-testid="stVerticalBlock"]>div:has(>.brandbar){margin-bottom:.8rem}
/* Navigation is rendered as a horizontal row below the brand header on desktop and mobile. */
[data-testid="stSidebar"]{display:none!important;visibility:hidden!important;width:0!important;min-width:0!important;max-width:0!important}
.brandbar{background:linear-gradient(115deg,#102844 0%,#174b70 58%,#1c6680 100%);color:#fff;border:1px solid #244d6c;border-radius:15px;padding:17px 22px;display:flex;align-items:center;gap:16px;margin:0 0 .45rem;box-shadow:0 8px 24px rgba(16,40,68,.13);min-height:88px}
.brandlogo{width:58px;height:58px;object-fit:contain;background:#fff;border-radius:11px;padding:5px;flex:0 0 auto}
.brandcopy{display:flex;flex-direction:column;gap:4px;min-width:0}.brandtitle{font-weight:850;font-size:1.5rem;letter-spacing:1.1px;line-height:1.15;color:#fff!important}.brandsub{color:#d7e7f2;font-size:.78rem;letter-spacing:.65px;font-weight:600}.brandmeta{margin-left:auto;color:#e3edf5;font-size:.78rem;border:1px solid #6b91a9;border-radius:999px;padding:7px 12px;white-space:nowrap}
.metric-card{background:white;border:1px solid #dfe6ef;border-radius:12px;padding:16px 18px;box-shadow:0 3px 12px #20344c07}
.metric-label{font-size:.82rem;color:#64748b;font-weight:650}.metric-value{font-size:1.9rem;font-weight:800;color:#132b4a;margin-top:5px}
.section-card{background:white;border:1px solid #dfe6ef;border-radius:12px;padding:16px 18px;margin-bottom:12px}
h1,h2,h3{color:#132b4a!important}div.stButton>button[kind="primary"]{background:#1769aa;border-color:#1769aa}
[data-testid="stDataFrame"]{background:white;border-radius:10px;border:1px solid #dbe4ef;overflow:hidden}
.small-note{color:#52657d;font-size:.86rem}
/* Professional contrast: readable alerts, buttons, labels and form controls */
[data-testid="stAlert"]{border-radius:10px!important;border:1px solid #cbd8e8!important;box-shadow:0 2px 8px rgba(19,43,74,.04)}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] strong{color:#17324f!important;opacity:1!important}
[data-testid="stAlert"] svg{fill:currentColor!important}
[data-testid="stAlert"]:has(svg[ data-testid="stIconWarning"]){background:#fff7df!important;border-color:#f0d58a!important}
[data-testid="stAlert"]:has(svg[ data-testid="stIconInfo"]){background:#eaf4ff!important;border-color:#b8d8fb!important}
[data-testid="stAlert"]:has(svg[ data-testid="stIconSuccess"]){background:#eaf8ef!important;border-color:#b8e2c5!important}
[data-testid="stAlert"]:has(svg[ data-testid="stIconError"]){background:#fff0f0!important;border-color:#f1b8b8!important}
.stApp, [data-testid="stMarkdownContainer"], [data-testid="stText"], label, p, li{color:#1d2a3b}
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label{color:#243b53!important;font-weight:600!important}
input, textarea, [data-baseweb="select"]>div{color:#172b43!important;background:#fff!important;border-color:#cbd5e1!important}
/* Keep disabled/read-only text readable on white fields (Order Number and WSP Rate). */
input:disabled, textarea:disabled, [data-testid="stTextInput"] input:disabled{color:#172b43!important;-webkit-text-fill-color:#172b43!important;opacity:1!important;background:#f8fafc!important}
/* Discount and WSP Rate use text fields, so no numeric +/- steppers are rendered. */
[data-testid="stDownloadButton"] button, div.stButton>button, [data-testid="stFormSubmitButton"] button{background:#fff!important;color:#17406b!important;border:1px solid #b8c8da!important;border-radius:8px!important;font-weight:600!important;min-height:2.45rem;transition:all .15s ease}
div.stButton>button:hover, [data-testid="stDownloadButton"] button:hover, [data-testid="stFormSubmitButton"] button:hover{background:#eaf3fb!important;border-color:#1769aa!important;color:#103d69!important}
div.stButton>button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"], [data-testid="stDownloadButton"] button[kind="primary"]{background:#1769aa!important;color:#fff!important;border-color:#1769aa!important}
div.stButton>button[kind="primary"] *, [data-testid="stFormSubmitButton"] button[kind="primary"] *{color:#fff!important}
[data-testid="stDataFrame"] *{color:#1d2a3b}
[data-testid="stDataFrame"] [role="gridcell"], [data-testid="stDataFrame"] [role="columnheader"]{justify-content:center!important;text-align:center!important}
[data-testid="stTable"] th,[data-testid="stTable"] td{text-align:center!important;vertical-align:middle!important}
hr{border-color:#dbe4ef!important}
@media(max-width:800px){
 .block-container{padding-left:.7rem;padding-right:.7rem}.brandbar{padding:12px;gap:10px;min-height:72px}.brandlogo{width:44px;height:44px}.brandtitle{font-size:1.08rem}.brandsub{font-size:.65rem}.brandmeta{display:none}
 /* Same horizontal navigation row is used on phones; it wraps neatly when needed. */
 .st-key-top_navigation{display:block!important;background:#f8f6ef;border:1px solid #d9e2ec;border-radius:12px;padding:8px 10px;margin:0 0 16px 0;box-shadow:0 3px 10px rgba(19,43,74,.08);position:relative;z-index:20}
 .st-key-top_navigation [data-testid="stRadio"]>div{display:flex!important;flex-direction:row!important;flex-wrap:wrap!important;gap:6px!important}
 .st-key-top_navigation [data-testid="stRadio"] label{background:#fff!important;border:1px solid #cbd5e1!important;border-radius:8px!important;padding:7px 10px!important;margin:0!important;min-height:36px!important}
 .st-key-top_navigation [data-testid="stRadio"] label[data-checked="true"]{background:#173b5c!important;border-color:#173b5c!important}
 .st-key-top_navigation [data-testid="stRadio"] label[data-checked="true"] *{color:#fff!important}
 .st-key-top_navigation [data-testid="stRadio"] label p{font-size:13px!important;font-weight:650!important;margin:0!important}
}


</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def db_url():
    url = os.getenv("DATABASE_URL", "").strip()
    try:
        url = url or str(st.secrets.get("DATABASE_URL", "")).strip()
    except Exception:
        pass
    # Reject the documentation example rather than attempting a connection to HOST.
    placeholders = ("USER:PASSWORD@HOST", "/DATABASE", "YOUR_HOST", "YOUR_PASSWORD")
    if any(marker.lower() in url.lower() for marker in placeholders):
        return ""
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://") and "+psycopg" not in url:
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


@st.cache_resource
def get_engine() -> Engine:
    url = db_url()
    if url:
        return create_engine(url, pool_pre_ping=True, pool_recycle=300, pool_size=5, max_overflow=10, pool_timeout=20, connect_args={"connect_timeout": 10}, future=True)
    # Local development only. Streamlit Cloud needs DATABASE_URL in App settings / Secrets.
    return create_engine(f"sqlite:///{BASE / 'shubhvastra_local.db'}", connect_args={"check_same_thread": False}, future=True)

engine = get_engine()


def q(sql, params=None):
    with engine.connect() as conn:
        df = pd.read_sql_query(text(sql), conn, params=params or {})
    # PostgreSQL folds unquoted SQL aliases to lowercase, unlike SQLite.
    # Normalize known report aliases so the existing UI receives stable names.
    canonical = {
        "dispatched": "Dispatched", "rate": "Rate", "discount": "Discount",
        "qty": "Qty", "amount": "Amount", "cancelled": "Cancelled",
        "size": "Size", "sr": "Sr", "agent": "Agent",
        "city": "City", "state": "State", "address": "Address",
    }
    rename = {col: canonical[col.lower()] for col in df.columns
              if isinstance(col, str) and col.lower() in canonical and col != canonical[col.lower()]}
    if rename:
        df = df.rename(columns=rename)
    return df


def one(sql, params=None):
    df = q(sql, params)
    return None if df.empty else df.iloc[0].to_dict()


def run(sql, params=None, returning=False):
    with engine.begin() as conn:
        result = conn.execute(text(sql), params or {})
        if returning:
            row = result.fetchone()
            return row[0] if row else None
        return result.rowcount


@st.cache_resource
def init_db():
    """Initialize/upgrade schema once per Streamlit process.

    PostgreSQL advisory transaction lock serializes schema upgrades across
    multiple Streamlit sessions/workers so concurrent ALTER TABLE statements
    do not deadlock each other.
    """
    identity = "INTEGER PRIMARY KEY AUTOINCREMENT" if engine.dialect.name == "sqlite" else "INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY"
    stmts = [
      f"CREATE TABLE IF NOT EXISTS agents (id {identity}, agent_name VARCHAR(200) NOT NULL UNIQUE, phone_number VARCHAR(100) NOT NULL, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)",
      f"CREATE TABLE IF NOT EXISTS parties (id {identity}, party_name VARCHAR(250) NOT NULL, phone_number VARCHAR(100) NOT NULL, address TEXT NOT NULL DEFAULT '', city VARCHAR(150) NOT NULL DEFAULT '', state VARCHAR(150) NOT NULL DEFAULT '', gst_number VARCHAR(100) NOT NULL DEFAULT '', reference VARCHAR(30) NOT NULL DEFAULT 'DIRECT', transport_details TEXT NOT NULL DEFAULT '', transport_gst_number VARCHAR(100) NOT NULL DEFAULT '', agent_id INTEGER NULL REFERENCES agents(id) ON DELETE RESTRICT, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)",
      f"CREATE TABLE IF NOT EXISTS orders (id {identity}, order_no INTEGER NOT NULL UNIQUE, order_date DATE NOT NULL, delivery_date DATE NULL, party_id INTEGER NOT NULL REFERENCES parties(id) ON DELETE RESTRICT, packaging TEXT NOT NULL DEFAULT '[]', gst_type VARCHAR(30) NOT NULL DEFAULT '', narration TEXT NOT NULL DEFAULT '', created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, cancelled INTEGER NOT NULL DEFAULT 0)",
      f"CREATE TABLE IF NOT EXISTS order_items (id {identity}, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE, sr_no INTEGER NOT NULL, particulars VARCHAR(250) NOT NULL, piece_rate NUMERIC(12,2) NOT NULL DEFAULT 0, discount NUMERIC(12,2) NOT NULL DEFAULT 0)",
      f"CREATE TABLE IF NOT EXISTS order_item_sizes (id {identity}, order_item_id INTEGER NOT NULL REFERENCES order_items(id) ON DELETE CASCADE, size_code VARCHAR(10) NOT NULL, ordered_qty INTEGER NOT NULL CHECK(ordered_qty > 0), cancelled INTEGER NOT NULL DEFAULT 0, UNIQUE(order_item_id,size_code))",
      f"CREATE TABLE IF NOT EXISTS order_dispatches (id {identity}, order_size_id INTEGER NOT NULL REFERENCES order_item_sizes(id) ON DELETE RESTRICT, dispatched_size VARCHAR(10) NOT NULL, qty INTEGER NOT NULL CHECK(qty > 0), dispatch_date DATE NOT NULL, details TEXT NOT NULL DEFAULT '', invoice_number VARCHAR(150) NOT NULL DEFAULT '', created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)",
      f"CREATE TABLE IF NOT EXISTS order_size_cancellations (id {identity}, order_size_id INTEGER NOT NULL REFERENCES order_item_sizes(id) ON DELETE CASCADE, qty INTEGER NOT NULL CHECK(qty > 0), details TEXT NOT NULL DEFAULT '', cancelled_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)",
      f"CREATE TABLE IF NOT EXISTS sku_master (id {identity}, sku_number VARCHAR(250) NOT NULL UNIQUE, sku_under VARCHAR(250) NOT NULL DEFAULT '', sale_rate NUMERIC(12,2) NOT NULL CHECK(sale_rate >= 0), created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)",
      f"CREATE TABLE IF NOT EXISTS users (id {identity}, username VARCHAR(100) NOT NULL UNIQUE, password_hash TEXT NOT NULL, role VARCHAR(20) NOT NULL DEFAULT 'staff', active INTEGER NOT NULL DEFAULT 1, agent_id INTEGER NULL REFERENCES agents(id) ON DELETE RESTRICT, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)"
    ]
    with engine.begin() as conn:
        if engine.dialect.name == "postgresql":
            # A transaction-scoped advisory lock coordinates startup migrations
            # across all app sessions and workers; released automatically on commit/rollback.
            conn.execute(text("SELECT pg_advisory_xact_lock(7420192615)"))
            conn.execute(text("SET LOCAL lock_timeout = '30s'"))
        for stmt in stmts: conn.execute(text(stmt))
        # Idempotent indexes improve common joins and report filters.
        index_stmts = [
            "CREATE INDEX IF NOT EXISTS idx_parties_agent_id ON parties(agent_id)",
            "CREATE INDEX IF NOT EXISTS idx_orders_party_id ON orders(party_id)",
            "CREATE INDEX IF NOT EXISTS idx_orders_order_date ON orders(order_date)",
            "CREATE INDEX IF NOT EXISTS idx_orders_order_no ON orders(order_no)",
            "CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id)",
            "CREATE INDEX IF NOT EXISTS idx_order_item_sizes_item_id ON order_item_sizes(order_item_id)",
            "CREATE INDEX IF NOT EXISTS idx_order_dispatches_size_id ON order_dispatches(order_size_id)",
            "CREATE INDEX IF NOT EXISTS idx_order_size_cancellations_size_id ON order_size_cancellations(order_size_id)",
        ]
        for stmt in index_stmts:
            conn.execute(text(stmt))
        # Add columns if upgrading a prior PostgreSQL schema.
        if engine.dialect.name == "postgresql":
            conn.execute(text("ALTER TABLE orders ADD COLUMN IF NOT EXISTS cancelled INTEGER NOT NULL DEFAULT 0"))
            conn.execute(text("ALTER TABLE orders ADD COLUMN IF NOT EXISTS gst_type VARCHAR(30) NOT NULL DEFAULT ''"))
            conn.execute(text("ALTER TABLE orders ADD COLUMN IF NOT EXISTS delivery_date DATE NULL"))
            conn.execute(text("ALTER TABLE order_item_sizes ADD COLUMN IF NOT EXISTS cancelled INTEGER NOT NULL DEFAULT 0"))
            conn.execute(text("ALTER TABLE order_dispatches ADD COLUMN IF NOT EXISTS invoice_number VARCHAR(150) NOT NULL DEFAULT ''"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS agent_id INTEGER NULL REFERENCES agents(id) ON DELETE RESTRICT"))
            conn.execute(text("ALTER TABLE sku_master ADD COLUMN IF NOT EXISTS sku_under VARCHAR(250) NOT NULL DEFAULT ''"))
        else:
            cols = {r[1] for r in conn.execute(text("PRAGMA table_info(orders)")).fetchall()}
            if "gst_type" not in cols:
                conn.execute(text("ALTER TABLE orders ADD COLUMN gst_type VARCHAR(30) NOT NULL DEFAULT ''"))
            if "delivery_date" not in cols:
                conn.execute(text("ALTER TABLE orders ADD COLUMN delivery_date DATE NULL"))
            user_cols = {r[1] for r in conn.execute(text("PRAGMA table_info(users)")).fetchall()}
            if "agent_id" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN agent_id INTEGER NULL REFERENCES agents(id) ON DELETE RESTRICT"))
            sku_cols = {r[1] for r in conn.execute(text("PRAGMA table_info(sku_master)")).fetchall()}
            if "sku_under" not in sku_cols:
                conn.execute(text("ALTER TABLE sku_master ADD COLUMN sku_under VARCHAR(250) NOT NULL DEFAULT ''"))
        # User accounts are created through first-run setup / Admin Panel.
        # Backfill SKU master from historic order items without changing saved order rates.
        conn.execute(text("""INSERT INTO sku_master(sku_number,sale_rate)
          SELECT TRIM(i.particulars), COALESCE(i.piece_rate,0) FROM order_items i
          WHERE TRIM(i.particulars)<>'' AND NOT EXISTS
          (SELECT 1 FROM sku_master s WHERE LOWER(s.sku_number)=LOWER(TRIM(i.particulars)))
          AND i.id=(SELECT MAX(i2.id) FROM order_items i2 WHERE LOWER(TRIM(i2.particulars))=LOWER(TRIM(i.particulars)))"""))

try:
    init_db()
except Exception as exc:
    # Never show the full connection string: it may contain database credentials.
    err = str(exc).lower()
    st.error("PostgreSQL database સાથે connection થઈ શક્યું નથી.")
    st.markdown("### આ રીતે સુધારો")
    st.markdown("""
1. Streamlit Cloud → **Manage app → Settings → Secrets** ખોલો.
2. `DATABASE_URL` ને તમારા PostgreSQL provider દ્વારા આપેલી **સંપૂર્ણ actual connection string** થી બદલો. `USER`, `PASSWORD`, `HOST`, `DATABASE` જેવા sample words જ રાખશો નહીં.
3. Connection string `postgresql://...` અથવા `postgresql+psycopg://...` formatમાં હોવી જોઈએ. Passwordમાં `@`, `#`, `/`, `:` જેવા special characters હોય તો URL-encode કરેલા હોવા જોઈએ.
4. PostgreSQL providerમાં database ચાલુ છે, credentials સાચાં છે અને external connections/SSL મંજૂર છે તેની ખાતરી કરો.
5. Secrets save કર્યા પછી app reboot કરો.

**Logs માં કઈ ભૂલ છે તે મુજબ:**
- `could not translate host name` → HOST/hostname ખોટું છે.
- `password authentication failed` → database username/password ખોટાં છે.
- `connection refused` અથવા timeout → database host/port, network access અથવા database status ચેક કરો.
- `database ... does not exist` → database name ખોટું છે અથવા database બનાવ્યું નથી.

આ test build માં application login disabled છે; PostgreSQL credentials ફક્ત database connection માટે છે.
""")
    with st.expander("Technical detail (credentials hidden)", expanded=True):
        if "could not translate host" in err or "name or service not known" in err or "temporary failure in name resolution" in err:
            st.code("CAUSE: PostgreSQL hostname resolve થતું નથી. DATABASE_URL માં provider આપેલો HOST તપાસો.")
        elif "password authentication failed" in err or "authentication failed" in err:
            st.code("CAUSE: PostgreSQL authentication નિષ્ફળ. Database username/password તપાસો; app login password અલગ છે.")
        elif "connection refused" in err:
            st.code("CAUSE: PostgreSQL server એ connection સ્વીકાર્યું નથી. Host/port, database status અને provider network access તપાસો.")
        elif "timeout" in err or "timed out" in err:
            st.code("CAUSE: PostgreSQL connection timeout. Provider database active છે અને external connections મંજૂર છે તેની ખાતરી કરો.")
        elif "does not exist" in err and "database" in err:
            st.code("CAUSE: PostgreSQL database મળતું નથી. Connection string માં database name તપાસો.")
        elif "no pg_hba.conf entry" in err or "not allowed to connect" in err:
            st.code("CAUSE: Provider તરફથી connection/IP મંજૂર નથી અથવા SSL/network policy મેળ ખાતી નથી.")
        elif "ssl" in err:
            st.code("CAUSE: SSL/TLS connection સમસ્યા. Provider ની ભલામણ કરેલી SSL connection string વાપરો.")
        elif "invalid connection option" in err or "invalid dsn" in err or "could not parse" in err:
            st.code("CAUSE: DATABASE_URL format ખોટું છે. Provider ની સંપૂર્ણ URI copy કરો; username/passwordમાં special characters URL-encode કરો.")
        elif "relation" in err and "does not exist" in err:
            st.code("CAUSE: Database schema/table અધૂરું છે. Logs માં tableનું નામ તપાસો; migration/setup ફરી ચકાસવું પડશે.")
        else:
            # Show a short sanitized cause. Never print the configured URI or credentials.
            import re
            safe_err = str(exc)
            configured_url = db_url()
            if configured_url:
                safe_err = safe_err.replace(configured_url, "[DATABASE_URL hidden]")
            safe_err = re.sub(r"(?i)(postgres(?:ql)?(?:\+psycopg)?://)[^\s'\"]+", r"\1[credentials hidden]", safe_err)
            safe_err = re.sub(r"(?i)(password|passwd|pwd)=([^\s&;]+)", r"\1=[hidden]", safe_err)
            st.code(f"{type(exc).__name__}: {safe_err[:500]}")
    st.stop()


# Authentication: first run requires creating the first administrator; no default credentials.
def current_user():
    return st.session_state.get("authenticated_user")

def is_admin():
    user = current_user()
    return bool(user and user.get("role") == "admin")

def require_login():
    return current_user() is not None

def show_first_admin_setup():
    st.title("SHUBHVASTRA — Initial Admin Setup")
    st.info("આ database માં હજી કોઈ user નથી. પહેલા મુખ્ય Admin username અને password બનાવો. કોઈ default password નથી.")
    with st.form("first_admin_setup"):
        username = st.text_input("Admin Username")
        password = st.text_input("Admin Password", type="password")
        confirm = st.text_input("Confirm Admin Password", type="password")
        submitted = st.form_submit_button("Create Main Admin", type="primary")
    if submitted:
        if not username.strip():
            st.error("Admin username જરૂરી છે.")
        elif len(password) < 10:
            st.error("Password ઓછામાં ઓછો 10 characters નો રાખો.")
        elif password != confirm:
            st.error("બંને password સરખા નથી.")
        elif one("SELECT id FROM users WHERE LOWER(username)=LOWER(:u)", {"u":username.strip()}):
            st.error("આ username પહેલેથી છે. બીજું username પસંદ કરો.")
        elif one("SELECT id FROM users WHERE role='admin' AND active=1 LIMIT 1"):
            st.error("Active Admin પહેલેથી છે. Login કરો.")
        else:
            run("INSERT INTO users(username,password_hash,role,active) VALUES(:u,:p,'admin',1)", {"u":username.strip(),"p":generate_password_hash(password)})
            st.success("Main Admin તૈયાર થયો. હવે તમારા username અને password થી login કરો.")
            st.rerun()

def show_login():
    st.title("SHUBHVASTRA Login")
    st.caption("તમારા Admin દ્વારા બનાવેલા username અને password થી જ login કરી શકશો.")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
    if submitted:
        user = one("SELECT id,username,password_hash,role,active,agent_id FROM users WHERE LOWER(username)=LOWER(:u)", {"u":username.strip()})
        if user and int(user["active"]) == 1 and check_password_hash(user["password_hash"], password):
            st.session_state["authenticated_user"] = {"id":int(user["id"]),"username":user["username"],"role":user["role"],"agent_id":(int(user["agent_id"]) if user.get("agent_id") is not None else None)}
            st.rerun()
        else:
            st.error("Username અથવા password ખોટો છે, અથવા user disabled છે.")
    # Intentionally no Forgot Password option. Admin must reset staff passwords from Utilities.

def df_download(df, filename, label="CSV Download"):
    out = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(label, out, file_name=filename, mime="text/csv", use_container_width=False)

def order_pdf_bytes(order, items_df, staff_copy=False):
    buff = io.BytesIO()
    doc = SimpleDocTemplate(buff, pagesize=A4, rightMargin=10*mm, leftMargin=10*mm, topMargin=8*mm, bottomMargin=12*mm)
    styles = getSampleStyleSheet()
    small = ParagraphStyle("OrderInfoSmall", parent=styles["BodyText"], fontName="Helvetica", fontSize=8, leading=10, textColor=colors.HexColor("#222222"))
    title_style = ParagraphStyle("CompactOrderTitle", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=13, alignment=TA_CENTER, spaceBefore=0, spaceAfter=5)
    label_style = ParagraphStyle("OrderInfoLabel", parent=small, fontName="Helvetica-Bold")
    # Header arranged to match the supplied reference image: two logos on one row,
    # TRISHIV on the left and SHUBHVASTRA on the right; contact details below.
    story = [Paragraph("<b>ORDER FORM</b>", ParagraphStyle("OrderFormTop", parent=styles["Heading1"], alignment=TA_CENTER, fontSize=15, leading=17, spaceAfter=3))]
    app_dir = BASE
    trishiv_logo = app_dir / "static" / "trishiv_logo.jpg"
    shubhvastra_logo = app_dir / "static" / "shubhvastra_logo.png"
    trishiv_left_image = PDFImage(str(trishiv_logo), width=43*mm, height=29*mm, kind="proportional") if trishiv_logo.exists() else Paragraph("<b>TRISHIV ENTERPRISE LLP</b>", small)
    shubhvastra_right_image = PDFImage(str(shubhvastra_logo), width=65*mm, height=25*mm, kind="proportional") if shubhvastra_logo.exists() else Paragraph("<b>SHUBHVASTRA</b>", small)
    brand_row = Table([[trishiv_left_image, shubhvastra_right_image]], colWidths=[95*mm, 95*mm], rowHeights=[32*mm], hAlign="LEFT")
    brand_row.setStyle(TableStyle([
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ALIGN",(0,0),(0,0),"LEFT"),("ALIGN",(1,0),(1,0),"RIGHT"),
        ("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),0),
        ("TOPPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),0)]))
    story.extend([brand_row, Spacer(1, 3*mm)])
    company_style = ParagraphStyle("CompanyContact", parent=small, fontSize=8, leading=10, textColor=colors.HexColor("#111111"), spaceAfter=1)
    story.extend([
        Paragraph("<b>Address:</b> 2005 New Sardar Traders Market (NSTM), Puna Kumbhariya Road, Surat 395010", company_style),
        Paragraph("<b>Phone Number:</b> 9537510757 (Bhavik), 9099444455 (Nimesh)", company_style),
        Spacer(1, 3*mm)
    ])
    def cell(label, value):
        val = str(value or "-").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return Paragraph(f"<b>{label}:</b> {val}", small)
    party_left = [cell("Party Name", order.get("party_name"))]
    if not staff_copy:
        party_left.append(cell("Address", order.get("address")))
    party_left.extend([cell("City", order.get("city")), cell("State", order.get("state"))])
    if not staff_copy:
        party_left.append(cell("Phone Number", order.get("phone_number")))
    party_left.append(cell("GST Number", order.get("gst_number")))
    # Agent details are shown only for parties whose Reference is AGENT.
    if str(order.get("reference") or "").strip().upper() == "AGENT" and str(order.get("agent_name") or "").strip():
        party_left.append(cell("Agent Name", order.get("agent_name")))
    order_right = [
        cell("Order Number", order.get("order_no")),
        cell("Order Date", str(order.get("order_date",""))[:10]),
        cell("Delivery Date", str(order.get("delivery_date",""))[:10] if order.get("delivery_date") else "-"),
    ]
    first_data = [[party_left, order_right]]
    first_table = Table(first_data, colWidths=[95*mm,95*mm], hAlign="LEFT")
    first_table.setStyle(TableStyle([
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#aab7c7")),
        ("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#f7f9fc")),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
    ]))
    transport_left = [cell("Transport Name", order.get("transport_details")), cell("Transport ID", order.get("transport_gst_number"))]
    gst_right = [cell("GST", order.get("gst_type")), cell("Packaging Details", order.get("packaging"))]
    second_table = Table([[transport_left, gst_right]], colWidths=[95*mm,95*mm], hAlign="LEFT")
    second_table.setStyle(TableStyle([
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#aab7c7")),
        ("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#f7f9fc")),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
    ]))
    item_details_style = ParagraphStyle("ItemDetailsCentered", parent=styles["Heading2"], alignment=TA_CENTER, fontName="Helvetica-Bold", fontSize=12, leading=14, spaceBefore=0, spaceAfter=2)
    story.extend([first_table, Spacer(1,2*mm), second_table, Spacer(1,5*mm), Paragraph("ITEM DETAILS", item_details_style)])
    data=[["Sr.","Particulars / SKU","M","L","XL","XXL","Discount","WSP Rate","Qty","Amount"]]
    total_qty=0; total_amount=0; grouped={}
    for r in items_df.to_dict("records"):
        sr=r.get("Sr",""); sku=r.get("Particulars","")
        key=(sr,sku,r.get("Discount",""),r.get("WSP Rate",r.get("Piece Rate","")))
        if key not in grouped: grouped[key]={"M":0,"L":0,"XL":0,"XXL":0}
        size=str(r.get("Size","")).upper()
        if size in grouped[key]: grouped[key][size]+=int(r.get("Qty",0) or 0)
    for (sr,sku,disc,rate),sizes in grouped.items():
        qty=sum(sizes.values()); amount=max(0,float(rate or 0)*(1-float(disc or 0)/100))*qty
        total_qty+=qty; total_amount+=amount
        data.append([str(sr),str(sku),str(sizes["M"]),str(sizes["L"]),str(sizes["XL"]),str(sizes["XXL"]),f"{float(disc or 0):g}%",f"{float(rate or 0):,.2f}",str(qty),f"{amount:,.2f}"])
    data.append(["","TOTAL","","","","","","",str(total_qty),f"{total_amount:,.2f}"])
    tab=Table(data,repeatRows=1,colWidths=[9*mm,43*mm,11*mm,11*mm,12*mm,13*mm,17*mm,19*mm,13*mm,23*mm])
    tab.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#F7F4EA")),("TEXTCOLOR",(0,0),(-1,0),colors.black),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),7.5),("GRID",(0,0),(-1,-1),0.45,colors.HexColor("#9aa8b8")),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ALIGN",(2,1),(-1,-1),"RIGHT"),("BACKGROUND",(0,-1),(-1,-1),colors.HexColor("#eaf3fb")),("FONTNAME",(0,-1),(-1,-1),"Helvetica-Bold"),("LEFTPADDING",(0,0),(-1,-1),3),("RIGHTPADDING",(0,0),(-1,-1),3),("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)]))
    story.extend([tab, Spacer(1,4*mm)])
    if order.get("narration"): story.append(Paragraph(f"<b>Additional Order Details:</b> {str(order['narration'])}",small))
    story.extend([Spacer(1,5*mm), Paragraph("<b>Please note:</b> This document is an Order Form only and is not a final GST Invoice.", ParagraphStyle("OrderDisclaimer", parent=small, alignment=TA_CENTER, fontSize=9, leading=11, textColor=colors.HexColor("#8B1E1E")))])
    doc.build(story)
    return buff.getvalue()

def order_pdf_filename(order):
    """Consistent PDF filename: order number_party name."""
    import re
    order_no = str(order.get("order_no") or "Order").strip()
    party = str(order.get("party_name") or "Party").strip()
    safe = lambda value: re.sub(r"[^A-Za-z0-9_-]+", "_", value).strip("_") or "NA"
    return f"{safe(order_no)}_{safe(party)}.pdf"

def money(v):
    try: return f"₹{float(v):,.2f}"
    except Exception: return "₹0.00"

def table(sql, params=None, key=None):
    df = q(sql, params)
    st.dataframe(df, use_container_width=True, hide_index=True, key=key)
    return df

@st.cache_data(ttl=10, show_spinner=False)
def get_parties(): return q("SELECT p.id,p.party_name,p.phone_number,p.address,p.city,p.state,p.gst_number,p.reference,p.transport_details,p.transport_gst_number,p.agent_id,COALESCE(a.agent_name,'') agent_name FROM parties p LEFT JOIN agents a ON a.id=p.agent_id ORDER BY p.party_name")
@st.cache_data(ttl=10, show_spinner=False)
def get_skus(): return q("SELECT id,sku_number,sku_under,sale_rate FROM sku_master ORDER BY sku_number")
def get_order_no(): return int(one("SELECT COALESCE(MAX(order_no),2100)+1 AS n FROM orders")["n"])
def get_dispatch_total(size_id): return int(one("SELECT COALESCE(SUM(qty),0) AS n FROM order_dispatches WHERE order_size_id=:id", {"id":int(size_id)})["n"])


def header():
    logo = BASE / "static" / "shubhvastra_logo.png"
    logo_html = f'<img class="brandlogo" src="data:image/png;base64,{__import__("base64").b64encode(logo.read_bytes()).decode()}" alt="Shubhvastra logo">' if logo.exists() else ''
    st.markdown(
        f'<div class="brandbar">{logo_html}<div class="brandcopy"><div class="brandtitle">SHUBHVASTRA</div>'
        f'<div class="brandsub">ORDER MANAGEMENT SYSTEM · {datetime.now(ZoneInfo("Asia/Kolkata")).year} EDITION</div></div>'
        '</div>',
        unsafe_allow_html=True
    )


def login_screen():
    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.title("SHUBHVASTRA Login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
    if submitted:
        user = one("SELECT id,username,password_hash,role,active,agent_id FROM users WHERE LOWER(username)=LOWER(:u)", {"u":username.strip()})
        if user and int(user["active"]) == 1 and check_password_hash(user["password_hash"], password):
            st.session_state["user"] = {"id":int(user["id"]),"username":user["username"],"role":user["role"],"agent_id":(int(user["agent_id"]) if user.get("agent_id") is not None else None)}
            st.rerun()
        else: st.error("Username અથવા password ખોટો છે.")
    st.markdown("</div>", unsafe_allow_html=True)



def page_agent_portal(view="dashboard"):
    """Read-only portal strictly scoped to the logged-in agent's assigned parties."""
    user = current_user() or {}
    aid = user.get("agent_id")
    agent = one("SELECT id, agent_name FROM agents WHERE id=:id", {"id": int(aid)}) if aid is not None else None
    if not agent:
        st.error("આ Agent user સાથે Agent Master mapping મળતું નથી. Admin ને mapping સુધારવા કહો.")
        return
    aid = int(agent["id"])
    agent_name = str(agent["agent_name"])

    if view == "dashboard":
        st.title(f"My Dashboard — {agent_name}")
        parties = q('''SELECT p.party_name AS "Party Name",p.phone_number AS "Phone Number",
            p.city AS City,p.state AS State,p.address AS Address,p.gst_number AS "GST Number",
            p.transport_details AS \"Transport Name\",p.transport_gst_number AS \"Transport ID\"
            FROM parties p WHERE p.agent_id=:aid ORDER BY p.party_name''', {"aid": aid})
        summary = one("SELECT COUNT(*) AS parties FROM parties WHERE agent_id=:aid", {"aid": aid})
        pending = one('''SELECT COUNT(DISTINCT o.id) AS orders, COALESCE(SUM(CASE WHEN o.cancelled=0 AND s.cancelled=0 THEN CASE WHEN s.ordered_qty-COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)-COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0)>0 THEN s.ordered_qty-COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)-COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) ELSE 0 END ELSE 0 END),0) AS qty
            FROM orders o JOIN parties p ON p.id=o.party_id JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id
            WHERE p.agent_id=:aid AND o.cancelled=0 AND s.cancelled=0 AND s.ordered_qty>COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)+COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0)''', {"aid": aid})
        dispatched = one('''SELECT COUNT(DISTINCT o.id) AS orders, COALESCE(SUM(d.qty),0) AS qty FROM order_dispatches d JOIN order_item_sizes s ON s.id=d.order_size_id JOIN order_items i ON i.id=s.order_item_id JOIN orders o ON o.id=i.order_id JOIN parties p ON p.id=o.party_id WHERE p.agent_id=:aid''', {"aid": aid})
        cancelled = one('''SELECT COUNT(DISTINCT o.id) AS orders, COALESCE(SUM(CASE WHEN o.cancelled=1 OR s.cancelled=1 THEN s.ordered_qty ELSE COALESCE(c.qty,0) END),0) AS qty FROM orders o JOIN parties p ON p.id=o.party_id LEFT JOIN order_items i ON i.order_id=o.id LEFT JOIN order_item_sizes s ON s.order_item_id=i.id LEFT JOIN order_size_cancellations c ON c.order_size_id=s.id WHERE p.agent_id=:aid AND (o.cancelled=1 OR s.cancelled=1 OR c.id IS NOT NULL)''', {"aid": aid})
        cols=st.columns(5)
        metrics=[("Total Parties",summary.get("parties",0)),("Pending Orders",pending.get("orders",0)),("Pending Pieces",pending.get("qty",0)),("Total Dispatched Orders",dispatched.get("orders",0)),("Total Cancle Orders",cancelled.get("orders",0))]
        for col,(label,value) in zip(cols,metrics):
            with col: st.markdown(f"<div class='metric-card'><div class='metric-label'>{label}</div><div class='metric-value'>{int(value or 0)}</div></div>", unsafe_allow_html=True)
        st.subheader("My Parties")
        st.caption("આ list માં ફક્ત તમારા Agent account સાથે જોડાયેલી Parties છે. આ પેજ read-only છે.")
        if parties.empty: st.info("આ Agent સાથે કોઈ Party જોડાયેલી નથી.")
        else: st.dataframe(parties.fillna(""), use_container_width=True, hide_index=True)
        return

    party_rows = q("SELECT id,party_name FROM parties WHERE agent_id=:aid ORDER BY party_name", {"aid": aid})
    if party_rows.empty:
        st.info("આ Agent સાથે કોઈ Party જોડાયેલી નથી.")
        return
    if view == "pending":
        title = "My Party Pending Orders"
        st.title(f"{title} — {agent_name}")
        options = [(None, "All My Party Pending Orders")] + [(int(r.id), str(r.party_name)) for r in party_rows.itertuples()]
        selected_party = st.selectbox("Select Party", options, format_func=lambda x: x[1], key="agent_portal_pending_party")[0]
        qty_expr = "CASE WHEN s.ordered_qty-COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)-COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0)>0 THEN s.ordered_qty-COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)-COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) ELSE 0 END"
        raw = q(f'''SELECT o.id AS order_id,o.order_no AS "Order No.",o.order_date AS "Order Date",p.id AS party_id,p.party_name AS "Party Name",i.particulars AS "SKU Code",s.size_code AS Size,{qty_expr} AS Qty,i.discount AS Discount,i.piece_rate AS Rate
            FROM orders o JOIN parties p ON p.id=o.party_id JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id
            WHERE p.agent_id=:aid AND o.cancelled=0 AND s.cancelled=0 AND {qty_expr}>0 ORDER BY o.order_no DESC,p.party_name,i.particulars''', {"aid": aid})
        filename = "shubhvastra_agent_pending_orders.pdf"
    elif view == "dispatched":
        title = "Total Dispatched Orders"
        st.title(f"{title} — {agent_name}")
        options = [(None, "All My Party Dispatched Orders")] + [(int(r.id), str(r.party_name)) for r in party_rows.itertuples()]
        selected_party = st.selectbox("Select Party", options, format_func=lambda x: x[1], key="agent_portal_dispatched_party")[0]
        raw = q('''SELECT o.id AS order_id,o.order_no AS "Order No.",o.order_date AS "Order Date",p.id AS party_id,p.party_name AS "Party Name",i.particulars AS "SKU Code",d.dispatched_size AS Size,d.qty AS Qty,i.discount AS Discount,i.piece_rate AS Rate
            FROM order_dispatches d JOIN order_item_sizes s ON s.id=d.order_size_id JOIN order_items i ON i.id=s.order_item_id JOIN orders o ON o.id=i.order_id JOIN parties p ON p.id=o.party_id
            WHERE p.agent_id=:aid ORDER BY o.order_no DESC,p.party_name,i.particulars''', {"aid": aid})
        filename = "shubhvastra_agent_dispatched_orders.pdf"
    else:
        title = "Total Cancle Orders"
        st.title(f"{title} — {agent_name}")
        options = [(None, "All My Party Cancelled Orders")] + [(int(r.id), str(r.party_name)) for r in party_rows.itertuples()]
        selected_party = st.selectbox("Select Party", options, format_func=lambda x: x[1], key="agent_portal_cancelled_party")[0]
        raw = q('''SELECT o.id AS order_id,o.order_no AS "Order No.",o.order_date AS "Order Date",p.id AS party_id,p.party_name AS "Party Name",i.particulars AS "SKU Code",s.size_code AS Size,
            CASE WHEN o.cancelled=1 OR s.cancelled=1 THEN s.ordered_qty ELSE COALESCE(c.qty,0) END AS Qty,
            i.discount AS Discount,i.piece_rate AS Rate
            FROM orders o JOIN parties p ON p.id=o.party_id JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id LEFT JOIN order_size_cancellations c ON c.order_size_id=s.id
            WHERE p.agent_id=:aid AND (o.cancelled=1 OR s.cancelled=1 OR c.id IS NOT NULL) ORDER BY o.order_no DESC,p.party_name,i.particulars''', {"aid": aid})
        filename = "shubhvastra_agent_cancelled_orders.pdf"

    if selected_party is not None:
        raw = raw[raw["party_id"] == int(selected_party)].copy()
    if not raw.empty:
        raw["Order Date"] = pd.to_datetime(raw["Order Date"], errors="coerce").dt.strftime("%d-%m-%Y").fillna("")
        raw["Qty"] = pd.to_numeric(raw["Qty"], errors="coerce").fillna(0)
        raw["Discount"] = pd.to_numeric(raw["Discount"], errors="coerce").fillna(0)
        raw["Rate"] = pd.to_numeric(raw["Rate"], errors="coerce").fillna(0)
        index_cols = ["order_id", "Order No.", "Order Date", "party_id", "Party Name", "SKU Code", "Discount", "Rate"]
        pivot = raw.pivot_table(index=index_cols, columns="Size", values="Qty", aggfunc="sum", fill_value=0).reset_index()
        pivot.columns.name = None
        for size in SIZES:
            if size not in pivot.columns: pivot[size] = 0
        pivot["Qty"] = pivot[SIZES].sum(axis=1)
        pivot["Amount"] = (pivot["Qty"] * pivot["Rate"] * (1 - pivot["Discount"] / 100)).clip(lower=0)
        df = pivot[["Order No.", "Order Date", "Party Name", "SKU Code", "M", "L", "XL", "XXL", "Qty", "Discount", "Amount"]].copy()
        for c in ["M", "L", "XL", "XXL", "Qty"]: df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
        for c in ["Discount", "Amount"]: df[c] = df[c].map(lambda x: f"₹{float(x or 0):,.2f}")
        df = df.sort_values(["Order No.", "Party Name", "SKU Code"], ascending=[False, True, True]).reset_index(drop=True)
    else:
        df = pd.DataFrame(columns=["Order No.", "Order Date", "Party Name", "SKU Code", "M", "L", "XL", "XXL", "Qty", "Discount", "Amount"])
    if df.empty: st.info("પસંદ કરેલી Party માટે records મળ્યા નથી.")
    else: st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Download PDF", pending_report_pdf_bytes(title, df), file_name=filename, mime="application/pdf", key=f"agent_portal_{view}_pdf", use_container_width=True)

@st.cache_data(ttl=20, show_spinner=False)
def _dashboard_performance_data():
    """One normalized row per ordered size; cancellations are excluded from pending."""
    data=q("""SELECT o.order_date AS order_date,
        s.ordered_qty AS ordered_qty, i.piece_rate AS rate, COALESCE(i.discount,0) AS discount,
        COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0) AS dispatched_qty,
        COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) AS "cancelled_qty"
        FROM orders o JOIN order_items i ON i.order_id=o.id
        JOIN order_item_sizes s ON s.order_item_id=i.id
        WHERE o.cancelled=0""")
    cols=['order_date','ordered_qty','rate','discount','dispatched_qty','cancelled_qty','pending_qty','ordered_amount','dispatched_amount','pending_amount']
    if data.empty:
        return pd.DataFrame(columns=cols)
    # q() applies display-friendly aliases (e.g. rate -> Rate) for report pages.
    # Dashboard calculations use internal lowercase keys, so normalize locally.
    data.columns = [str(col).strip().lower() for col in data.columns]
    # Keep the dashboard resilient if a database query returns an optional field
    # with a different alias or an empty result shape.
    for col in ['order_date','ordered_qty','rate','discount','dispatched_qty','cancelled_qty']:
        if col not in data.columns:
            data[col] = 0 if col != 'order_date' else None
    data['order_date']=pd.to_datetime(data['order_date'],errors='coerce')
    for c in ['ordered_qty','rate','discount','dispatched_qty','cancelled_qty']:
        data[c]=pd.to_numeric(data[c],errors='coerce').fillna(0)
    data['pending_qty']=(data['ordered_qty']-data['dispatched_qty']-data['cancelled_qty']).clip(lower=0)
    factor=(1-data['discount']/100).clip(lower=0)
    data['ordered_amount']=(data['ordered_qty']*data['rate']*factor).round(2)
    data['dispatched_amount']=(data['dispatched_qty']*data['rate']*factor).round(2)
    data['pending_amount']=(data['pending_qty']*data['rate']*factor).round(2)
    return data.dropna(subset=['order_date'])


def _dashboard_period_summary(data, period):
    if data.empty:
        return pd.DataFrame()
    work=data.copy()
    if period=='month':
        work['Period']=work['order_date'].dt.to_period('M').dt.to_timestamp()
        label_format='%b %Y'
    else:
        work['Period']=work['order_date'].dt.year.astype(str)
        label_format=None
    result=work.groupby('Period',sort=True).agg(
        **{'Total Order Qty':('ordered_qty','sum'),'Total Order Amount':('ordered_amount','sum'),
           'Dispatched Qty':('dispatched_qty','sum'),'Dispatched Amount':('dispatched_amount','sum'),
           'Pending Qty':('pending_qty','sum'),'Pending Amount':('pending_amount','sum')}).reset_index()
    if period=='month': result['Period']=pd.to_datetime(result['Period']).dt.strftime(label_format)
    return result


def _dashboard_column_chart(summary, period_label, value_columns, chart_title, y_axis_title, currency=False):
    """Render grouped 2D vertical columns with explicit, business-friendly axis titles."""
    import altair as alt

    chart_data=summary[['Period']+value_columns].melt(
        id_vars=['Period'], var_name='Series', value_name='Value'
    )
    chart_data['Value']=pd.to_numeric(chart_data['Value'],errors='coerce').fillna(0)
    value_format=',.0f' if not currency else ',.0f'
    y_axis=alt.Axis(
        title=y_axis_title,
        format=value_format,
        labelFontSize=12,
        titleFontSize=13,
        titleFontWeight='bold',
        grid=True,
        gridOpacity=0.18,
        tickMinStep=1
    )
    x_axis=alt.Axis(
        title=period_label,
        labelAngle=0,
        labelFontSize=12,
        titleFontSize=13,
        titleFontWeight='bold',
        labelLimit=120
    )
    chart=alt.Chart(chart_data).mark_bar(
        cornerRadiusTopLeft=4,
        cornerRadiusTopRight=4,
        size=28
    ).encode(
        x=alt.X('Period:N', title=period_label, axis=x_axis,
                sort=summary['Period'].astype(str).tolist()),
        xOffset=alt.XOffset('Series:N', sort=value_columns),
        y=alt.Y('Value:Q', title=y_axis_title, axis=y_axis, stack=None, scale=alt.Scale(zero=True)),
        color=alt.Color(
            'Series:N',
            title='Performance',
            sort=value_columns,
            scale=alt.Scale(
                domain=value_columns,
                range=['#244A73','#279B8A','#E3A33D']
            ),
            legend=alt.Legend(orient='top', titleFontSize=12, labelFontSize=11)
        ),
        tooltip=[
            alt.Tooltip('Period:N', title=period_label),
            alt.Tooltip('Series:N', title='Category'),
            alt.Tooltip('Value:Q', title=y_axis_title, format=',.2f' if currency else ',.0f')
        ]
    ).properties(
        title=alt.TitleParams(text=chart_title, anchor='start', fontSize=16, fontWeight='bold'),
        height=340
    ).configure_view(
        stroke='transparent'
    ).configure_axis(
        domainColor='#AAB7C4',
        tickColor='#AAB7C4',
        labelColor='#34495E',
        titleColor='#24364B'
    ).configure_legend(
        labelColor='#34495E',
        titleColor='#24364B',
        padding=8,
        symbolType='square'
    )
    st.altair_chart(chart, use_container_width=True)


def page_dashboard():
    st.title("Dashboard")
    stats = [
      ("Total Parties", "SELECT COUNT(*) n FROM parties"),
      ("Total Agents", "SELECT COUNT(*) n FROM agents"),
      ("Total SKU", "SELECT COUNT(*) n FROM sku_master"),
      ("Total Orders", "SELECT COUNT(*) n FROM orders"),
      ("Pending Orders", "SELECT COUNT(DISTINCT o.id) n FROM orders o JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id WHERE o.cancelled=0 AND s.cancelled=0 AND s.ordered_qty>(SELECT COALESCE(SUM(d.qty),0) FROM order_dispatches d WHERE d.order_size_id=s.id)+(SELECT COALESCE(SUM(c.qty),0) FROM order_size_cancellations c WHERE c.order_size_id=s.id)")]
    cols=st.columns(5)
    for col,(label,sql) in zip(cols,stats):
        try:
            result=one(sql)
            val=int((result or {}).get("n",0) or 0)
            with col:
                st.markdown(f"<div class='metric-card'><div class='metric-label'>{label}</div><div class='metric-value'>{val}</div></div>",unsafe_allow_html=True)
        except Exception as dashboard_stat_error:
            with col:
                st.markdown(f"<div class='metric-card'><div class='metric-label'>{label}</div><div class='metric-value'>—</div></div>",unsafe_allow_html=True)
            st.warning(f"{label} ગણતરી થઈ શકી નથી. Database schema / connection તપાસો. Detail: {dashboard_stat_error}")

    try:
        perf=_dashboard_performance_data()
    except Exception as dashboard_perf_error:
        st.error(f"Dashboard Performance Report લોડ થઈ શક્યો નથી: {dashboard_perf_error}")
        st.info("Dashboardના બાકીના વિભાગો ઉપલબ્ધ રહેશે. કૃપા કરીને આ error detail મોકલો જેથી ચોક્કસ query સુધારી શકાય.")
        return
    st.divider()
    st.header('Month Wise Growth Report')
    if perf.empty:
        st.info('હજુ Order data ઉપલબ્ધ નથી. Order save થયા પછી અહીં Month Wise અને Year Wise Graph દેખાશે.')
        return
    available_years=sorted(perf['order_date'].dt.year.dropna().astype(int).unique().tolist(),reverse=True)
    f1,f2=st.columns(2)
    selected_year=f1.selectbox('Select Year for Month Wise Report',available_years,key='dashboard_month_year')
    month_options=['All Months']+list(range(1,13))
    selected_month=f2.selectbox('Select Month',month_options,format_func=lambda x:'All Months' if x=='All Months' else date(2000,int(x),1).strftime('%B'),key='dashboard_month_filter')
    month_data=perf[perf['order_date'].dt.year==int(selected_year)].copy()
    if selected_month!='All Months': month_data=month_data[month_data['order_date'].dt.month==int(selected_month)]
    monthly=_dashboard_period_summary(month_data,'month')
    if monthly.empty:
        st.info('આ Month / Year માટે કોઈ Order records નથી.')
    else:
        _dashboard_column_chart(
            monthly,'Month',
            ['Total Order Qty','Dispatched Qty','Pending Qty'],
            'Month Wise Order & Dispatch Quantity','Quantity (Pcs)'
        )
        _dashboard_column_chart(
            monthly,'Month',
            ['Total Order Amount','Dispatched Amount','Pending Amount'],
            'Month Wise Order & Dispatch Amount','Amount (₹)',currency=True
        )
        st.dataframe(monthly,use_container_width=True,hide_index=True,column_config={c:st.column_config.Column(c,alignment='center') for c in monthly.columns})

    st.divider()
    st.header('Year Wise Growth Report')
    year_options=['All Years']+available_years
    selected_year_filter=st.selectbox('Year Wise Report Filter',year_options,format_func=lambda x:'All Years' if x=='All Years' else str(x),key='dashboard_year_filter')
    year_data=perf.copy()
    if selected_year_filter!='All Years': year_data=year_data[year_data['order_date'].dt.year==int(selected_year_filter)]
    yearly=_dashboard_period_summary(year_data,'year')
    if yearly.empty:
        st.info('પસંદ કરેલા Year માટે કોઈ Order records નથી.')
    else:
        _dashboard_column_chart(
            yearly,'Year',
            ['Total Order Qty','Dispatched Qty','Pending Qty'],
            'Year Wise Order & Dispatch Quantity','Quantity (Pcs)'
        )
        _dashboard_column_chart(
            yearly,'Year',
            ['Total Order Amount','Dispatched Amount','Pending Amount'],
            'Year Wise Order & Dispatch Amount','Amount (₹)',currency=True
        )
        st.dataframe(yearly,use_container_width=True,hide_index=True,column_config={c:st.column_config.Column(c,alignment='center') for c in yearly.columns})


def page_agents():
    st.title("Agent Master")
    # Incrementing the widget-key version after a successful save clears both inputs
    # without mutating Streamlit widget state after instantiation.
    form_version = int(st.session_state.get("agent_add_form_version", 0))
    with st.expander("＋ Add New Agent", expanded=False):
        with st.form(f"agent_add_{form_version}"):
            a,b=st.columns(2)
            name=a.text_input("Agent Name *", key=f"agent_add_name_{form_version}")
            phone=b.text_input("Phone Number *", key=f"agent_add_phone_{form_version}")
            if st.form_submit_button("Save Agent",type="primary"):
                if not name.strip() or not phone.strip():
                    st.error("Agent Name અને Phone જરૂરી છે.")
                elif one("SELECT id FROM agents WHERE LOWER(agent_name)=LOWER(:n)",{"n":name.strip()}):
                    st.error("આ Agent Name પહેલેથી છે.")
                else:
                    run("INSERT INTO agents(agent_name,phone_number) VALUES(:n,:p)",{"n":name.strip(),"p":phone.strip()})
                    st.session_state["agent_add_form_version"] = form_version + 1
                    st.success("Agent save થયો. હવે આગળનો Agent દાખલ કરી શકો છો.")
                    st.rerun()
    # Internal ID is retained in the database but intentionally hidden from this list.
    df=table('SELECT agent_name AS "Agent Name",phone_number AS "Phone Number" FROM agents ORDER BY agent_name')
    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)
        if is_admin():
            with st.expander("Edit Agent"):
                agent_rows=q("SELECT id,agent_name,phone_number FROM agents ORDER BY agent_name")
                aid=st.selectbox("Select Agent",agent_rows.id.tolist(),format_func=lambda x: agent_rows.loc[agent_rows.id==x,"agent_name"].iloc[0],key="agent_edit_id")
                old=one("SELECT * FROM agents WHERE id=:id",{"id":int(aid)})
                with st.form("agent_edit"):
                    n=st.text_input("Agent Name",old["agent_name"]); p=st.text_input("Phone Number",old["phone_number"])
                    if st.form_submit_button("Save Changes",type="primary"):
                        if not n.strip() or not p.strip():
                            st.error("Agent Name અને Phone જરૂરી છે.")
                        else:
                            run("UPDATE agents SET agent_name=:n,phone_number=:p WHERE id=:id",{"n":n.strip(),"p":p.strip(),"id":int(aid)})
                            st.success("Agent update થયો.")
                            st.rerun()


def page_parties():
    st.title("Party Master")
    flash=st.session_state.pop("party_master_flash",None)
    if flash: st.success(flash)
    agents=q("SELECT id,agent_name FROM agents ORDER BY agent_name")
    with st.expander("＋ Add New Party", expanded=False):
        # Keep Reference outside a form so the Agent Name field reacts immediately.
        c=st.columns(3); name=c[0].text_input("Party Name *",key="party_add_name"); phone=c[1].text_input("Phone Number *",key="party_add_phone"); reference=c[2].selectbox("Reference *",REFERENCES,key="party_add_reference")
        c=st.columns(3); address=c[0].text_input("Address",key="party_add_address"); city=c[1].text_input("City *",key="party_add_city"); state=c[2].text_input("State *",key="party_add_state")
        c=st.columns(3); gst=c[0].text_input("Party GST Number",key="party_add_gst"); transport=c[1].text_input("Transport Name",key="party_add_transport"); tgst=c[2].text_input("Transport ID",key="party_add_transport_id")
        aid=None
        if reference == "AGENT":
            st.caption("Reference Agent પસંદ કરેલ હોવાથી Agent Name ફરજિયાત છે.")
            aid=st.selectbox("Agent Name *",agents.id.tolist(),index=None,placeholder="Select Agent",format_func=lambda x:agents.loc[agents.id==x,"agent_name"].iloc[0],key="party_add_agent") if not agents.empty else None
        if st.button("Save Party",type="primary",key="party_add_save"):
            if not all([name.strip(),phone.strip(),city.strip(),state.strip()]): st.error("Party Name, Phone, City અને State જરૂરી છે.")
            elif reference == "AGENT" and aid is None: st.error("Reference Agent પસંદ કર્યું છે. Agent Name ફરજિયાત છે.")
            elif one("SELECT id FROM parties WHERE LOWER(party_name)=LOWER(:n) AND phone_number=:p AND LOWER(city)=LOWER(:c) AND LOWER(state)=LOWER(:s)",{"n":name.strip(),"p":phone.strip(),"c":city.strip(),"s":state.strip()}): st.error("આ જ વિગતોવાળી Party પહેલેથી છે.")
            else:
                run("INSERT INTO parties(party_name,phone_number,address,city,state,gst_number,reference,transport_details,transport_gst_number,agent_id) VALUES(:n,:p,:a,:c,:s,:g,:r,:t,:tg,:aid)",{"n":name.strip(),"p":phone.strip(),"a":address.strip(),"c":city.strip(),"s":state.strip(),"g":gst.strip(),"r":reference,"t":transport.strip(),"tg":tgst.strip(),"aid":aid})
                st.session_state["party_master_flash"]="New Party successfully saved. "
                for k in ["party_add_name","party_add_phone","party_add_address","party_add_city","party_add_state","party_add_gst","party_add_transport","party_add_transport_id","party_add_agent"]:
                    st.session_state.pop(k,None)
                st.rerun()
    search=st.text_input(
        "🔎 Search Party",
        placeholder="Party name, phone, city, state, GST, agent અથવા transport લખો...",
        key="party_master_search_live",
    )
    # Live party-wise order summary. LEFT JOIN keeps every party visible, including parties with no orders.
    df=q("""
        WITH dispatch_totals AS (
            SELECT order_size_id, SUM(qty) AS dispatched_qty
            FROM order_dispatches GROUP BY order_size_id
        ), cancellation_totals AS (
            SELECT order_size_id, SUM(qty) AS cancelled_qty
            FROM order_size_cancellations GROUP BY order_size_id
        ), size_rows AS (
            SELECT o.party_id, s.ordered_qty,
                   COALESCE(d.dispatched_qty,0) AS dispatched_qty,
                   COALESCE(c.cancelled_qty,0) AS cancelled_qty,
                   COALESCE(i.piece_rate,0) AS piece_rate,
                   COALESCE(i.discount,0) AS discount,
                   CASE WHEN s.ordered_qty-COALESCE(d.dispatched_qty,0)-COALESCE(c.cancelled_qty,0)>0
                        THEN s.ordered_qty-COALESCE(d.dispatched_qty,0)-COALESCE(c.cancelled_qty,0) ELSE 0 END AS pending_qty
            FROM orders o
            JOIN order_items i ON i.order_id=o.id
            JOIN order_item_sizes s ON s.order_item_id=i.id
            LEFT JOIN dispatch_totals d ON d.order_size_id=s.id
            LEFT JOIN cancellation_totals c ON c.order_size_id=s.id
            WHERE COALESCE(o.cancelled,0)=0
        ), party_totals AS (
            SELECT party_id,
                   SUM(ordered_qty) AS total_order_qty,
                   SUM(ordered_qty*piece_rate*(1-discount/100.0)) AS total_order_amount,
                   SUM(pending_qty) AS pending_order_qty,
                   SUM(pending_qty*piece_rate*(1-discount/100.0)) AS pending_order_amount,
                   SUM(dispatched_qty) AS dispatched_order_qty,
                   SUM(dispatched_qty*piece_rate*(1-discount/100.0)) AS dispatched_order_amount
            FROM size_rows GROUP BY party_id
        )
        SELECT p.party_name AS "Party Name",p.phone_number AS "Phone Number",
               p.city AS City,p.state AS State,p.gst_number AS "Party GST Number",
               p.reference AS Reference,COALESCE(a.agent_name,'') AS Agent,
               p.transport_details AS "Transport Name",p.transport_gst_number AS "Transport ID",
               p.address AS Address,
               COALESCE(t.total_order_qty,0) AS "Total Order Qty",
               COALESCE(t.total_order_amount,0) AS "Total Order Amount",
               COALESCE(t.pending_order_qty,0) AS "Pending Order Qty",
               COALESCE(t.pending_order_amount,0) AS "Pending Order Amount",
               COALESCE(t.dispatched_order_qty,0) AS "Dispatched Order Qty",
               COALESCE(t.dispatched_order_amount,0) AS "Dispatched Order Amount",
               p.id AS _party_id
        FROM parties p
        LEFT JOIN agents a ON a.id=p.agent_id
        LEFT JOIN party_totals t ON t.party_id=p.id
        ORDER BY p.party_name
    """)
    # Keep numeric summaries readable and consistent for parties with no orders.
    for _col in ["Total Order Qty", "Pending Order Qty", "Dispatched Order Qty"]:
        if _col in df.columns:
            df[_col] = pd.to_numeric(df[_col], errors="coerce").fillna(0).astype(int)
    for _col in ["Total Order Amount", "Pending Order Amount", "Dispatched Order Amount"]:
        if _col in df.columns:
            df[_col] = pd.to_numeric(df[_col], errors="coerce").fillna(0).map(lambda v: f"₹{v:,.2f}")
    if search.strip() and not df.empty:
        needle=search.strip().casefold()
        mask=df.fillna("").astype(str).apply(lambda col: col.str.casefold().str.contains(needle,regex=False)).any(axis=1)
        df=df.loc[mask].reset_index(drop=True)
    # HTML table with a genuinely sticky first column (Party Name), like Excel Freeze First Column.
    # Streamlit's native dataframe grid does not expose a supported frozen-column setting.
    party_display = df.drop(columns=["_party_id"],errors="ignore").copy()
    party_html = party_display.to_html(index=False, escape=True, border=0, classes="party-master-freeze-table")
    st.markdown("""
    <style>
      .party-master-scroll{width:100%;max-width:100%;overflow-x:auto;overflow-y:auto;max-height:72vh;
        border:1px solid #d7e1ec;border-radius:10px;background:#fff;position:relative;}
      .party-master-freeze-table{border-collapse:separate!important;border-spacing:0!important;
        min-width:1900px!important;width:max-content!important;font-size:13px!important;white-space:nowrap!important;}
      .party-master-freeze-table th,.party-master-freeze-table td{padding:9px 12px!important;
        border-bottom:1px solid #e5ebf2!important;border-right:1px solid #edf1f5!important;
        text-align:center!important;color:#1d2a3b!important;background:#fff;}
      .party-master-freeze-table thead th{position:sticky;top:0;z-index:4;background:#173b5c!important;color:#fff!important;font-weight:700!important;}
      .party-master-freeze-table th:first-child,.party-master-freeze-table td:first-child{
        position:sticky;left:0;z-index:3;min-width:190px;max-width:260px;text-align:left!important;
        font-weight:700;background:#f7faff!important;box-shadow:2px 0 4px rgba(20,45,70,.10);}
      .party-master-freeze-table thead th:first-child{z-index:6;background:#173b5c!important;color:#fff!important;}
      .party-master-freeze-table tbody tr:hover td{background:#eef6ff!important;}
      .party-master-freeze-table tbody tr:hover td:first-child{background:#e3effc!important;}
    </style>
    """, unsafe_allow_html=True)
    st.markdown(f'<div class="party-master-scroll">{party_html}</div>', unsafe_allow_html=True)
    if not df.empty:
        if is_admin():
            with st.expander("Edit Selected Party"):
                pid=st.selectbox("Select Party",df["_party_id"].tolist(),format_func=lambda x:df.loc[df["_party_id"]==x,"Party Name"].iloc[0],key="party_edit_id")
                old=one("SELECT * FROM parties WHERE id=:id",{"id":int(pid)})
                with st.form("party_edit"):
                    c=st.columns(3); n=c[0].text_input("Party Name",old["party_name"]); p=c[1].text_input("Phone",old["phone_number"]); ref=c[2].selectbox("Reference",REFERENCES,index=REFERENCES.index(old["reference"]) if old["reference"] in REFERENCES else 1)
                    c=st.columns(3); a=c[0].text_input("Address",old.get("address",old.get("Address","")) or ""); city=c[1].text_input("City",old.get("city",old.get("City","")) or ""); state=c[2].text_input("State",old.get("state",old.get("State","")) or "")
                    c=st.columns(3); gst=c[0].text_input("Party GST Number",old.get("gst_number",old.get("GST Number","")) or ""); td=c[1].text_input("Transport Name",old.get("transport_details",old.get("Transport Details","")) or ""); tg=c[2].text_input("Transport ID",old.get("transport_gst_number",old.get("Transport GST Number","")) or "")
                    aid_opts=[None]+agents.id.tolist(); cur=old["agent_id"] if old["agent_id"] in aid_opts else None
                    aid=st.selectbox("Agent",aid_opts,index=aid_opts.index(cur),format_func=lambda x:"— None —" if x is None else agents.loc[agents.id==x,"agent_name"].iloc[0])
                    if st.form_submit_button("Save Changes",type="primary"):
                        run("UPDATE parties SET party_name=:n,phone_number=:p,address=:a,city=:c,state=:s,gst_number=:g,reference=:r,transport_details=:td,transport_gst_number=:tg,agent_id=:aid WHERE id=:id",{"n":n.strip(),"p":p.strip(),"a":a.strip(),"c":city.strip(),"s":state.strip(),"g":gst.strip(),"r":ref,"td":td.strip(),"tg":tg.strip(),"aid":aid,"id":int(pid)}); st.session_state["party_master_flash"]="Party details successfully updated."; st.rerun()
    if is_admin():
        df_download(df.drop(columns=["_party_id"],errors="ignore"),"shubhvastra_parties.csv","Export Parties CSV")
        export_cols=["Party Name","Phone Number","Address","City","State","Party GST Number","Reference","Agent Name","Transport Name","Transport ID"]
        template_df=pd.DataFrame(columns=export_cols)
        template_buffer=io.BytesIO()
        try:
            with pd.ExcelWriter(template_buffer,engine="openpyxl") as writer:
                template_df.to_excel(writer,index=False,sheet_name="Parties")
            st.download_button("Download Party Excel Template",data=template_buffer.getvalue(),file_name="Shubhvastra_Party_Import_Template.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        except ImportError:
            st.warning("Excel Template માટે openpyxl package ઉપલબ્ધ નથી. requirements.txt update કરીને app redeploy કરો; ત્યાં સુધી CSV Import/Export વાપરી શકો છો.")
            df_download(template_df,"Shubhvastra_Party_Import_Template.csv","Download Party CSV Template")
        st.subheader("Import Parties Excel / CSV")
        
        uploaded=st.file_uploader("Party Excel અથવા CSV upload કરો",type=["csv","xlsx"],key="party_csv_excel")
    else:
        uploaded=None
    if is_admin() and uploaded and st.button("Import Party Excel / CSV"):
        try:
            if uploaded.name.lower().endswith(".xlsx"):
                rows=pd.read_excel(io.BytesIO(uploaded.getvalue()),dtype=str).fillna("").to_dict(orient="records")
            else:
                rows=list(csv.DictReader(io.StringIO(uploaded.getvalue().decode("utf-8-sig"))))
            agmap={str(x.agent_name).lower():int(x.id) for x in agents.itertuples()}; count=0
            with engine.begin() as conn:
                for idx,r in enumerate(rows,2):
                    nm=(r.get("Party Name") or "").strip(); ph=(r.get("Phone Number") or "").strip(); city=(r.get("City") or "").strip(); state=(r.get("State") or "").strip()
                    if not nm: continue
                    exists=conn.execute(text("SELECT id FROM parties WHERE LOWER(party_name)=LOWER(:n) AND phone_number=:p AND LOWER(city)=LOWER(:c) AND LOWER(state)=LOWER(:s)"),{"n":nm,"p":ph,"c":city,"s":state}).first()
                    if exists: continue
                    conn.execute(text("INSERT INTO parties(party_name,phone_number,address,city,state,gst_number,reference,transport_details,transport_gst_number,agent_id) VALUES(:n,:p,:a,:c,:s,:g,:r,:td,:tg,:aid)"),{"n":nm,"p":ph,"a":r.get("Address", ""),"c":city,"s":state,"g":r.get("Party GST Number", r.get("GST Number", "")),"r":r.get("Reference","DIRECT") or "DIRECT","td":r.get("Transport Name", r.get("Transport Details","")),"tg":r.get("Transport ID", r.get("Transport GST Number","")),"aid":agmap.get((r.get("Agent Name") or "").strip().lower())}); count+=1
            st.success(f"{count} Party import થઈ."); st.rerun()
        except Exception as e: st.error(f"Excel / CSV import failed: {e}")


def page_sku():
    st.title("Item Master")
    tabs=st.tabs(["Add New SKU","Edit SKU"])
    with tabs[0]:
        with st.form("sku_add",clear_on_submit=True):
            c=st.columns(3)
            sku=c[0].text_input("SKU Name *",placeholder="Enter SKU name")
            sku_under=c[1].text_input("SKU Under *",placeholder="Enter SKU category / group")
            rate=c[2].number_input("Sale Rate *",min_value=0.0,step=1.0,format="%.2f")
            if st.form_submit_button("Save SKU",type="primary"):
                if not sku.strip(): st.error("SKU Name જરૂરી છે.")
                elif not sku_under.strip(): st.error("SKU Under જરૂરી છે.")
                elif one("SELECT id FROM sku_master WHERE LOWER(sku_number)=LOWER(:s)",{"s":sku.strip()}): st.error("આ SKU Name પહેલેથી છે.")
                else:
                    run("INSERT INTO sku_master(sku_number,sku_under,sale_rate) VALUES(:s,:u,:r)",{"s":sku.strip(),"u":sku_under.strip(),"r":rate})
                    st.success("SKU save થયો."); st.rerun()
        table("SELECT sku_number AS \"SKU Name\",sku_under AS \"SKU Under\",sale_rate AS \"Sale Rate\" FROM sku_master ORDER BY sku_number")
    with tabs[1]:
        if not is_admin():
            st.info("SKU edit માત્ર Admin કરી શકે છે.")
        else:
            df=get_skus()
            if df.empty: st.info("હજુ SKU નથી.")
            else:
                sid=st.selectbox("SKU List",df.id.tolist(),format_func=lambda x:df.loc[df.id==x,"sku_number"].iloc[0],key="sku_edit_id")
                old=one("SELECT * FROM sku_master WHERE id=:id",{"id":int(sid)})
                with st.form("sku_edit_form"):
                    c=st.columns(3)
                    n=c[0].text_input("SKU Name *",old["sku_number"])
                    u=c[1].text_input("SKU Under *",old.get("sku_under", ""))
                    r=c[2].number_input("Sale Rate *",min_value=0.0,value=float(old["sale_rate"]),step=1.0,format="%.2f")
                    if st.form_submit_button("Save Changes",type="primary"):
                        if not n.strip(): st.error("SKU Name જરૂરી છે.")
                        elif not u.strip(): st.error("SKU Under જરૂરી છે.")
                        else:
                            run("UPDATE sku_master SET sku_number=:s,sku_under=:u,sale_rate=:r,updated_at=CURRENT_TIMESTAMP WHERE id=:id",{"s":n.strip(),"u":u.strip(),"r":r,"id":int(sid)})
                            st.success("SKU update થયો. જૂના orders ના rates બદલાતા નથી."); st.rerun()
                st.dataframe(df[["sku_number","sku_under","sale_rate"]].rename(columns={"sku_number":"SKU Name","sku_under":"SKU Under","sale_rate":"Sale Rate"}),use_container_width=True,hide_index=True)
        st.caption("SKU Master ના rate માત્ર નવા Order માટે default થાય છે. જૂના order_items.piece_rate અલગથી સાચવાય છે.")
        if is_admin():
            df=get_skus(); df_download(df.rename(columns={"sku_number":"SKU Name","sku_under":"SKU Under","sale_rate":"Sale Rate"}),"shubhvastra_sku.csv","Export SKU CSV")


def render_whatsapp_pdf_share(pdf_bytes, filename, message, key):
    """Share a generated PDF through the device share sheet when supported.
    On desktop browsers without file sharing, open WhatsApp Web with a message;
    the user can attach the downloaded PDF manually.
    """
    payload=base64.b64encode(pdf_bytes).decode("ascii")
    safe_name=json.dumps(str(filename))
    safe_message=json.dumps(str(message))
    component_html=f"""
    <div style="font-family:Arial,sans-serif">
      <button id="share_{key}" style="width:100%;min-height:42px;border:1px solid #198754;border-radius:8px;background:#e9f7ef;color:#146c43;font-weight:700;font-size:14px;cursor:pointer">
        Share PDF on WhatsApp
      </button>
      <div id="share_status_{key}" style="font-size:12px;color:#52657d;margin-top:4px"></div>
    </div>
    <script>
    (() => {{
      const b64="{payload}";
      const filename={safe_name};
      const message={safe_message};
      const button=document.getElementById("share_{key}");
      const status=document.getElementById("share_status_{key}");
      button.addEventListener("click", async () => {{
        const raw=atob(b64), bytes=new Uint8Array(raw.length);
        for(let i=0;i<raw.length;i++) bytes[i]=raw.charCodeAt(i);
        const file=new File([bytes],filename,{{type:"application/pdf"}});
        try {{
          if(navigator.share && navigator.canShare && navigator.canShare({{files:[file]}})) {{
            await navigator.share({{title:filename,text:message,files:[file]}});
            status.textContent="Share sheet opened. WhatsApp પસંદ કરીને Send કરો.";
          }} else {{
            const url="https://web.whatsapp.com/send?text="+encodeURIComponent(message);
            window.open(url,"_blank","noopener");
            status.textContent="WhatsApp ખૂલ્યું. Download કરેલી PDF chat માં attach કરીને મોકલો.";
          }}
        }} catch(err) {{
          if(err && err.name==="AbortError") {{
            status.textContent="Sharing cancel થયું.";
          }} else {{
            window.open("https://web.whatsapp.com/send?text="+encodeURIComponent(message),"_blank","noopener");
            status.textContent="WhatsApp ખૂલ્યું. PDF download કરીને chat માં attach કરો.";
          }}
        }}
      }});
    }})();
    </script>
    """
    st.components.v1.html(component_html,height=58,scrolling=False)


def page_order_form(edit_id=None):
    if str(current_user().get("role", "staff")).lower() == "member":
        edit_id = None
    st.title("New Order" if not edit_id else f"Edit Order #{edit_id}")
    parties=get_parties(); skus=get_skus()
    if parties.empty: st.warning("Order બનાવવા પહેલાં Party Master માં Party ઉમેરો."); return
    existing=one("SELECT * FROM orders WHERE id=:id",{"id":int(edit_id)}) if edit_id else None
    if edit_id and not existing: st.error("Order મળ્યો નથી."); return
    old_items=q("""SELECT i.* FROM order_items i
        WHERE i.order_id=:id AND EXISTS (
          SELECT 1 FROM order_item_sizes s
          WHERE s.order_item_id=i.id AND s.cancelled=0
            AND s.ordered_qty
              - COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)
              - COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) > 0
        ) ORDER BY i.sr_no""",{"id":int(edit_id)}) if edit_id else pd.DataFrame()
    for ix,row in old_items.iterrows():
        # Always use Series.get() here. q() normalizes SQL aliases such as
        # discount -> Discount on PostgreSQL, so attribute-style access is not portable.
        old_sku = row.get("particulars", row.get("Particulars", ""))
        old_rate = row.get("piece_rate", row.get("Piece Rate", 0))
        old_discount = row.get("Discount", row.get("discount", 0))
        if f"ord_sku_{ix}" not in st.session_state:
            st.session_state[f"ord_sku_{ix}"]=str(old_sku or "")
        if f"ord_rate_{ix}" not in st.session_state:
            st.session_state[f"ord_rate_{ix}"]=float(old_rate or 0)
        if f"ord_disc_{ix}" not in st.session_state:
            st.session_state[f"ord_disc_{ix}"]=float(old_discount or 0)
        sz=q("""SELECT s.size_code,
            CASE WHEN s.ordered_qty
              - COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)
              - COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) > 0
              THEN s.ordered_qty
              - COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)
              - COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0)
              ELSE 0 END AS pending_qty
            FROM order_item_sizes s WHERE s.order_item_id=:id AND s.cancelled=0""",{"id":int(row.id)})
        for size in SIZES:
            if f"ord_qty_{ix}_{size}" not in st.session_state:
                st.session_state[f"ord_qty_{ix}_{size}"]=int(sz.loc[sz.size_code==size,"pending_qty"].sum())
    if "new_order_row_count" not in st.session_state: st.session_state["new_order_row_count"]=max(5,len(old_items) if edit_id else 5)
    row_count=max(5,int(st.session_state["new_order_row_count"]),len(old_items) if edit_id else 5)
    pids=[0]+parties.id.astype(int).tolist()
    def label_party(pid):
        if not pid: return "Select Party"
        rr=parties.loc[parties.id==pid]
        return rr.iloc[0].party_name if not rr.empty else str(pid)
    default_party=int(existing["party_id"]) if existing else 0
    top=st.columns([2,1.2,1])
    party_key=f"ord_party_{edit_id or 'new'}"
    if party_key not in st.session_state: st.session_state[party_key]=default_party
    party_id=top[0].selectbox("Party Name *",pids,index=pids.index(st.session_state[party_key]) if st.session_state[party_key] in pids else 0,format_func=label_party,key=party_key,disabled=bool(edit_id))
    od_default=str(existing["order_date"])[:10] if existing else date.today().isoformat()
    od=top[1].date_input("Order Date *",value=date.fromisoformat(od_default),key=f"ord_date_{edit_id or 'new'}",disabled=bool(edit_id))
    shown_no=int(existing["order_no"]) if existing else get_order_no()
    top[2].text_input("Order Number",str(shown_no),disabled=True,key=f"ord_no_{edit_id or 'new'}")
    if party_id:
        party=parties.loc[parties.id==party_id].iloc[0]
        info=st.columns(4)
        info[0].text_input("Phone",str(party.phone_number),disabled=True,key=f"ord_phone_{edit_id or 'new'}")
        info[1].text_input("City",str(party.get("City", party.get("city", "")) or ""),disabled=True,key=f"ord_city_{edit_id or 'new'}")
        info[2].text_input("State",str(party.get("State", party.get("state", "")) or ""),disabled=True,key=f"ord_state_{edit_id or 'new'}")
        info[3].text_input("Agent",str(party.agent_name),disabled=True,key=f"ord_agent_{edit_id or 'new'}")
    st.subheader("Item Details")
    # Keep the SKU dropdown available in New Order and allow authorized users
    # to add a missing SKU without leaving this screen.
    if str(current_user().get("role", "staff")).lower() in ("admin", "member"):
        with st.expander("＋ Add New SKU (without leaving New Order)", expanded=False):
            with st.form("new_order_inline_sku_add", clear_on_submit=True):
                add_cols = st.columns(3)
                inline_sku = add_cols[0].text_input("SKU Name *", placeholder="Enter SKU name")
                inline_under = add_cols[1].text_input("SKU Under *", placeholder="Enter SKU category / group")
                inline_rate = add_cols[2].number_input("Sale Rate *", min_value=0.0, step=1.0, format="%.2f", key="new_order_inline_sku_rate")
                if st.form_submit_button("Save New SKU", type="primary"):
                    if not inline_sku.strip():
                        st.error("SKU Name જરૂરી છે.")
                    elif not inline_under.strip():
                        st.error("SKU Under જરૂરી છે.")
                    elif one("SELECT id FROM sku_master WHERE LOWER(sku_number)=LOWER(:s)", {"s": inline_sku.strip()}):
                        st.error("આ SKU Name પહેલેથી છે.")
                    else:
                        run("INSERT INTO sku_master(sku_number,sku_under,sale_rate) VALUES(:s,:u,:r)", {"s": inline_sku.strip(), "u": inline_under.strip(), "r": inline_rate})
                        st.success("નવો SKU save થયો. હવે SKU dropdown માંથી પસંદ કરી શકશો.")
                        st.rerun()
    # Refresh the master list on each rerun so newly added SKUs immediately
    # appear in every item row dropdown.
    skus = get_skus()
    sku_options=[""]+skus.sku_number.astype(str).tolist()
    rows=[]
    # Desktop: one compact horizontal row per item. Mobile: responsive wrapped fields.
    st.markdown("""<style>
    div[class*="st-key-order_item_card_"] {border:1px solid #d7e0ea;border-radius:10px;padding:10px 12px 8px;margin:0 0 10px;background:#fff;}
    div[class*="st-key-order_item_card_"] [data-testid="stVerticalBlock"]{gap:.35rem!important;}
    div[class*="st-key-order_item_card_"] [data-testid="stHorizontalBlock"]{gap:8px!important;align-items:end!important;flex-wrap:nowrap!important;}
    div[class*="st-key-order_item_card_"] [data-testid="column"]{min-width:0!important;}
    div[class*="st-key-order_item_card_"] [data-testid="stWidgetLabel"] label{font-size:12px!important;font-weight:650!important;color:#29445f!important;}
    div[class*="st-key-order_item_card_"] input{color:#172b43!important;-webkit-text-fill-color:#172b43!important;min-height:38px!important;}
    div[class*="st-key-order_item_card_"] [data-testid="stNumberInput"] button{display:none!important;}
    .mobile-item-amount{display:none}
    @media(max-width:1100px){
      div[class*="st-key-order_item_card_"]{padding:10px 9px!important;margin-bottom:10px!important;overflow:hidden!important;}
      div[class*="st-key-order_item_card_"] [data-testid="stHorizontalBlock"]{display:flex!important;gap:6px!important;flex-wrap:wrap!important;align-items:end!important;}
      /* SKU gets its own full-width row; four sizes share one row; pricing fields share the next row. */
      div[class*="st-key-order_item_card_"] [data-testid="column"]{flex-grow:0!important;flex-shrink:0!important;min-width:0!important;max-width:none!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(1){flex:0 0 100%!important;width:100%!important;max-width:100%!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(2),
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(3),
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(4),
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(5){flex:0 0 calc(25% - 5px)!important;width:calc(25% - 5px)!important;max-width:calc(25% - 5px)!important;}
      /* Mobile order: M, L, XL, XXL, Qty, Discount, Amount. WSP Rate remains desktop-only. */
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(2),
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(3),
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(4),
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(5),
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(8){flex:0 0 calc(20% - 5px)!important;width:calc(20% - 5px)!important;max-width:calc(20% - 5px)!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(8){order:6!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(6){flex:0 0 100%!important;width:100%!important;max-width:100%!important;order:7!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(7){display:none!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(2){order:2!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(3){order:3!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(4){order:4!important;}
      div[class*="st-key-order_item_card_"] [data-testid="column"]:nth-child(5){order:5!important;}
      div[class*="st-key-order_item_card_"] input{min-height:40px!important;font-size:14px!important;}
      div[class*="st-key-order_item_card_"] [data-testid="stWidgetLabel"] label{font-size:11px!important;white-space:normal!important;}
      .mobile-item-amount{display:block!important;margin-top:7px;padding:7px 10px;background:#eaf3fb;border:1px solid #c8dced;border-radius:7px;text-align:right;font-weight:750;color:#173b5c!important;font-size:13px}
    }
    </style>""",unsafe_allow_html=True)
    last_filled=False
    for ix in range(row_count):
        old=old_items.iloc[ix] if edit_id and ix<len(old_items) else None
        with st.container(key=f"order_item_card_{ix}",border=False):
            st.markdown(f"**Item {ix+1}**")
            skey=f"ord_sku_{ix}"
            if skey not in st.session_state: st.session_state[skey]=str(old.particulars) if old is not None else ""
            cur=st.session_state[skey]
            previous_sku_key=f"ord_last_sku_{ix}"
            previous_sku=st.session_state.get(previous_sku_key,cur)
            opts=sku_options.copy()
            if cur and cur not in opts: opts.insert(1,cur)
            item_cols=st.columns([2.0,.68,.68,.68,.68,.95,1.05,.85])
            # Restore the original searchable dropdown. Users can select an
            # existing SKU, or add a missing one using the inline form above.
            selected_index = opts.index(cur) if cur in opts else 0
            sku=item_cols[0].selectbox("SKU Code / Particulars", options=opts, index=selected_index, format_func=lambda v: "Choose SKU Code" if v == "" else str(v), key=skey, disabled=bool(edit_id and old is not None))
            sku_match=skus.loc[skus.sku_number.astype(str).str.strip().str.casefold()==str(sku).strip().casefold()] if not skus.empty and str(sku).strip() else pd.DataFrame()
            sku_rate=float(old.piece_rate) if (edit_id and old is not None) else (float(sku_match.iloc[0]["sale_rate"]) if not sku_match.empty else 0.0)
            visible_rate_key=f"ord_rate_visible_{ix}_{edit_id or 'new'}"
            if sku != previous_sku:
                st.session_state[visible_rate_key]=f"{sku_rate:.2f}"
            st.session_state[previous_sku_key]=sku
            rate_default=sku_rate
            rkey=f"ord_rate_{ix}"
            # Existing order lines retain their original saved rate; new lines use Item Master rate.
            rate=sku_rate
            st.session_state[rkey]=sku_rate
            sizes={}
            for j,size in enumerate(SIZES):
                qkey=f"ord_qty_{ix}_{size}"
                if qkey not in st.session_state: st.session_state[qkey]=None
                qvalue=item_cols[j+1].number_input(size,min_value=0,step=1,value=st.session_state[qkey],key=qkey,format="%d")
                sizes[size]=qvalue
            disc_key=f"ord_disc_{ix}"
            if disc_key not in st.session_state:
                old_discount = old.get("Discount", old.get("discount", 0)) if old is not None else 0
                st.session_state[disc_key]=f"{float(old_discount or 0):.2f}"
            else: st.session_state[disc_key]=str(st.session_state[disc_key])
            disc_text_value=item_cols[5].text_input("Discount (%)",key=disc_key,disabled=bool(edit_id),placeholder="0")
            try:
                disc=float(str(disc_text_value or "0").replace(",", "").replace("%", "").strip() or 0)
                if disc<0 or disc>100: raise ValueError
            except ValueError:
                st.error(f"Row {ix+1}: Discount 0 થી 100 વચ્ચે દાખલ કરો.")
                disc=0.0
            st.session_state[visible_rate_key]=f"{float(sku_rate):.2f}"
            item_cols[6].text_input("WSP Rate (₹)",key=visible_rate_key,disabled=True)
            if sku and sku_match.empty:
                item_cols[0].caption("આ SKU Code Item Master માં મળ્યો નથી.")
            # Recalculate the row total from all four size inputs on every rerun.
            # Assign the widget state before creating the disabled text field so
            # Streamlit does not keep displaying a stale initial value (often 0).
            qty=sum(int(v or 0) for v in sizes.values())
            total_qty_key=f"ord_total_qty_{ix}"
            st.session_state[total_qty_key]=f"{qty} Pcs"
            item_cols[7].text_input("QTY",disabled=True,key=total_qty_key)
            row_amount=max(0.0,float(rate or 0)*(1-float(disc or 0)/100))*qty
            st.markdown(f'<div class="mobile-item-amount">Amount: ₹{row_amount:,.2f}</div>',unsafe_allow_html=True)
            rows.append({"sku":sku,"rate":rate,"discount":disc,"sizes":sizes,"qty":qty,"amount":row_amount,"old_item_id":int(old.id) if old is not None else None})
            if ix==row_count-1 and (sku or qty>0): last_filled=True

    if last_filled and row_count<999:
        st.session_state["new_order_row_count"]=row_count+1
        st.rerun()
    # Live order totals: size quantities summed per row and amount after percentage discount.
    order_total_qty=sum(int(r.get("qty",0) or 0) for r in rows)
    order_total_amount=sum(float(r.get("amount",0) or 0) for r in rows)
    total_cards=st.columns(2)
    total_cards[0].metric("Total Qty", f"{order_total_qty} Pcs")
    total_cards[1].metric("Total Amount", f"₹{order_total_amount:,.2f}")

    packaging_options=["Chain Bag","Box Packing","Sherwani Bag Packaging"]
    old_pack=[]
    if existing:
        try: old_pack=json.loads(existing.get("packaging") or "[]")
        except Exception: old_pack=[]
    st.subheader("Packaging *")
    pack_cols=st.columns(3)
    packaging=[]
    for pi, pack_name in enumerate(packaging_options):
        if pack_cols[pi].checkbox(pack_name, value=(pack_name in old_pack), key=f"ord_pack_check_{pi}_{edit_id or 'new'}", disabled=bool(edit_id)):
            packaging.append(pack_name)
    st.subheader("GST *")
    gst_options=["5% GST","5-18% GST"]
    old_gst=str(existing.get("gst_type") or "") if existing else ""
    gst=st.radio("GST *",gst_options,index=gst_options.index(old_gst) if old_gst in gst_options else None,horizontal=True,key=f"ord_gst_{edit_id or 'new'}",disabled=bool(edit_id),label_visibility="collapsed")
    delivery_default=str(existing.get("delivery_date") or date.today().isoformat())[:10] if existing else date.today().isoformat()
    delivery_date=st.date_input("Delivery Date *", value=date.fromisoformat(delivery_default), key=f"ord_delivery_date_{edit_id or 'new'}", disabled=bool(edit_id))
    narration=st.text_area("Additional Order Details",value=str(existing["narration"] or "") if existing else "",key=f"ord_narration_{edit_id or 'new'}",disabled=bool(edit_id))
    buttons=st.columns(2)
    save=buttons[0].button("Save Order" if not edit_id else "Save Item Changes",type="primary",use_container_width=True)
    clean=buttons[1].button("Clean Form",use_container_width=True)
    if clean:
        st.session_state["confirm_clean_order_form"]=True
    if st.session_state.get("confirm_clean_order_form"):
        st.warning("શું તમે આ આખું order form clean કરવા માંગો છો?")
        yes,no=st.columns(2)
        if yes.button("Yes, Clean Form",type="primary"):
            for k in list(st.session_state.keys()):
                if k.startswith(("ord_sku_","ord_rate_","ord_disc_","ord_qty_","ord_last_sku_","ord_pack_","ord_gst_","ord_narration_","ord_party_","ord_date_")): st.session_state.pop(k,None)
            was_editing = bool(edit_id)
            st.session_state["new_order_row_count"]=5
            st.session_state.pop("confirm_clean_order_form",None)
            st.session_state.pop("edit_order_id",None)
            st.session_state["pending_page"]="Utilities" if was_editing else "New Order"
            if was_editing:
                st.session_state["top_utilities_submenu"]="Order History / Order List"
            st.rerun()
        if no.button("No, Go Back"): st.session_state.pop("confirm_clean_order_form",None); st.rerun()
    if save:
        try:
            if not party_id: raise ValueError("પહેલાં Party પસંદ કરો.")
            if not packaging: raise ValueError("Packaging પસંદ કરવું જરૂરી છે.")
            if not gst: raise ValueError("GST option પસંદ કરવો જરૂરી છે.")
            cleaned=[]
            for r in rows:
                if not str(r["sku"]).strip(): continue
                if str(r["sku"]).strip().casefold() not in {str(v).strip().casefold() for v in skus.sku_number.tolist()}:
                    raise ValueError(f"{r['sku']}: આ SKU Code Item Master માં મળ્યો નથી. સાચો SKU Code દાખલ કરો.")
                if sum(int(x or 0) for x in r["sizes"].values())<=0 and not (edit_id and r.get("old_item_id")):
                    raise ValueError(f"{r['sku']}: ઓછામાં ઓછી એક size quantity આપો.")
                cleaned.append(r)
            if not cleaned: raise ValueError("ઓછામાં ઓછો એક item ઉમેરો.")
            with engine.begin() as conn:
                if edit_id:
                    # Preserve order identity and all dispatch/cancellation history.
                    # Existing lines update only their pending quantities in-place.
                    oid=int(edit_id)
                    order_no=int(existing["order_no"])
                    for ix,r in enumerate(cleaned,1):
                        old_item_id=r.get("old_item_id")
                        if old_item_id:
                            size_rows=conn.execute(text("""SELECT s.id,s.size_code,s.ordered_qty,
                                COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0) AS dispatched_qty,
                                COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) AS cancelled_qty
                                FROM order_item_sizes s WHERE s.order_item_id=:iid"""),{"iid":int(old_item_id)}).mappings().all()
                            for sr in size_rows:
                                pending=int(sr["ordered_qty"])-int(sr["dispatched_qty"])-int(sr["cancelled_qty"])
                                requested=int(r["sizes"].get(str(sr["size_code"]),0) or 0)
                                if requested < 0:
                                    raise ValueError("Pending quantity negative ન હોઈ શકે.")
                                new_ordered=int(sr["dispatched_qty"])+int(sr["cancelled_qty"])+requested
                                if new_ordered <= 0:
                                    conn.execute(text("DELETE FROM order_item_sizes WHERE id=:sid"),{"sid":int(sr["id"])})
                                else:
                                    conn.execute(text("UPDATE order_item_sizes SET ordered_qty=:qty WHERE id=:sid"),{"qty":new_ordered,"sid":int(sr["id"])})
                            # New sizes can be added to this same SKU line.
                            for size,qty in r["sizes"].items():
                                if int(qty or 0)<=0:
                                    continue
                                found=conn.execute(text("SELECT id FROM order_item_sizes WHERE order_item_id=:iid AND size_code=:size"),{"iid":int(old_item_id),"size":size}).fetchone()
                                if not found:
                                    conn.execute(text("INSERT INTO order_item_sizes(order_item_id,size_code,ordered_qty) VALUES(:iid,:size,:qty)"),{"iid":int(old_item_id),"size":size,"qty":int(qty)})
                        else:
                            iid=conn.execute(text("INSERT INTO order_items(order_id,sr_no,particulars,piece_rate,discount) VALUES(:o,:sr,:sku,:rate,:disc) RETURNING id"),{"o":oid,"sr":10000+ix,"sku":r["sku"],"rate":r["rate"],"disc":r["discount"]}).scalar_one()
                            for size,qty in r["sizes"].items():
                                if int(qty or 0)>0:
                                    conn.execute(text("INSERT INTO order_item_sizes(order_item_id,size_code,ordered_qty) VALUES(:i,:s,:q)"),{"i":iid,"s":size,"q":int(qty)})
                else:
                    if engine.dialect.name == "postgresql": conn.execute(text("LOCK TABLE orders IN EXCLUSIVE MODE"))
                    order_no=int(conn.execute(text("SELECT COALESCE(MAX(order_no),2100)+1 FROM orders")).scalar_one())
                    oid=conn.execute(text("INSERT INTO orders(order_no,order_date,delivery_date,party_id,packaging,gst_type,narration) VALUES(:no,:d,:dd,:p,:pack,:gst,:n) RETURNING id"),{"no":order_no,"d":od,"dd":delivery_date,"p":int(party_id),"pack":json.dumps(packaging),"gst":gst,"n":narration.strip()}).scalar_one()
                    for ix,r in enumerate(cleaned,1):
                        iid=conn.execute(text("INSERT INTO order_items(order_id,sr_no,particulars,piece_rate,discount) VALUES(:o,:sr,:sku,:rate,:disc) RETURNING id"),{"o":oid,"sr":ix,"sku":r["sku"],"rate":r["rate"],"disc":r["discount"]}).scalar_one()
                        for size,qty in r["sizes"].items():
                            if int(qty or 0)>0:
                                conn.execute(text("INSERT INTO order_item_sizes(order_item_id,size_code,ordered_qty) VALUES(:i,:s,:q)"),{"i":iid,"s":size,"q":int(qty)})
            if edit_id:
                for k in list(st.session_state.keys()):
                    if k.startswith(("ord_sku_","ord_rate_","ord_disc_","ord_qty_","ord_last_sku_","ord_pack_","ord_gst_","ord_narration_","ord_party_","ord_date_","ord_delivery_date_")):
                        st.session_state.pop(k,None)
                st.session_state.pop("edit_order_id",None)
                st.session_state["new_order_row_count"]=5
                st.session_state["pending_page"]="Utilities"
                st.session_state["top_utilities_submenu"]="Order History / Order List"
                st.session_state["order_history_search"]=""
                st.success(f"Order #{order_no} update થયો.")
                st.rerun()
            st.session_state["last_saved_order_id"]=int(oid); st.session_state["show_pdf_prompt"]=True
            st.success(f"Order #{order_no} save થયો. હવે PDF save કરવી છે?")
            st.rerun()
        except Exception as e: st.error(f"Order save ન થયો: {e}")
    if st.session_state.get("show_pdf_prompt") and st.session_state.get("last_saved_order_id"):
        st.info("શું આ Order ની PDF download કરવી છે?")
        oid=int(st.session_state["last_saved_order_id"])
        odf=q("SELECT o.*,p.party_name,p.phone_number,p.address,p.city,p.state,p.gst_number,p.reference,p.transport_details,p.transport_gst_number,COALESCE(a.agent_name,'') agent_name FROM orders o JOIN parties p ON p.id=o.party_id LEFT JOIN agents a ON a.id=p.agent_id WHERE o.id=:id",{"id":oid}).iloc[0].to_dict()
        try: odf["packaging"]=", ".join(json.loads(odf.get("packaging") or "[]"))
        except Exception: pass
        it=q('SELECT i.sr_no AS "Sr",i.particulars AS "Particulars",i.piece_rate AS "WSP Rate",i.discount AS "Discount",s.size_code AS "Size",s.ordered_qty AS "Qty",(SELECT COALESCE(SUM(d.qty),0) FROM order_dispatches d WHERE d.order_size_id=s.id) AS "Dispatched" FROM order_items i JOIN order_item_sizes s ON s.order_item_id=i.id WHERE i.order_id=:id ORDER BY i.sr_no,s.size_code',{"id":oid})
        pdf_data=order_pdf_bytes(odf,it,staff_copy=False)
        staff_pdf_data=order_pdf_bytes(odf,it,staff_copy=True)
        def finish_after_pdf_download():
            for k in list(st.session_state.keys()):
                if k.startswith(("ord_sku_","ord_rate_","ord_disc_","ord_qty_","ord_last_sku_","ord_pack_","ord_gst_","ord_narration_","ord_party_","ord_date_","ord_delivery_date_")):
                    st.session_state.pop(k,None)
            st.session_state["new_order_row_count"]=5
            st.session_state.pop("show_pdf_prompt",None)
            st.session_state.pop("last_saved_order_id",None)
            st.session_state.pop("edit_order_id",None)
            st.session_state.pop("confirm_clean_order_form",None)
            st.session_state["pending_page"]="New Order"
        pdf_cols=st.columns(3)
        pdf_filename=order_pdf_filename(odf)
        pdf_cols[0].download_button("Agent PDF Download",pdf_data,file_name=pdf_filename,mime="application/pdf",type="primary",key=f"agent_pdf_{oid}",use_container_width=True,on_click=finish_after_pdf_download)
        pdf_cols[1].download_button("Staff PDF Download",staff_pdf_data,file_name=pdf_filename,mime="application/pdf",key=f"staff_pdf_{oid}",use_container_width=True,on_click=finish_after_pdf_download)
        if pdf_cols[2].button("No PDF Download",use_container_width=True,key=f"no_pdf_{oid}"):
            finish_after_pdf_download()
            st.rerun()
        render_whatsapp_pdf_share(pdf_data,pdf_filename,
            f"Order #{odf.get('order_no')} - {odf.get('party_name')}",f"order_{oid}")


def page_orders():
    st.markdown("""
    <style>
    @media (max-width: 767px) {
      .st-key-order_list_mobile_scope [data-testid="stHorizontalBlock"] {
        display:grid !important; grid-template-columns:repeat(2,minmax(0,1fr)) !important;
        gap:10px 12px !important; align-items:start !important;
      }
      .st-key-order_list_mobile_scope [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        width:auto !important; min-width:0 !important; flex:unset !important; padding:0 !important;
      }
      .st-key-order_list_mobile_scope .order-list-header {display:none !important;}
      .st-key-order_list_mobile_scope .order-mobile-label {
        display:block !important; margin:0 0 4px 0 !important; color:#64748b !important;
        font-size:11px !important; line-height:1.25 !important; font-weight:750 !important;
        letter-spacing:.25px !important; text-transform:uppercase !important;
      }
      .st-key-order_list_mobile_scope [data-testid="stVerticalBlockBorderWrapper"] {
        border:1px solid #d7e1ec !important; border-radius:14px !important;
        background:#fff !important; box-shadow:0 2px 9px rgba(24,49,78,.06) !important;
        padding:13px 14px !important; margin:0 0 12px 0 !important;
      }
      .st-key-order_list_mobile_scope [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p {
        margin-bottom:2px !important; overflow-wrap:anywhere !important;
        font-size:14px !important; line-height:1.35 !important;
      }
      .st-key-order_list_mobile_scope [data-testid="stButton"] button,
      .st-key-order_list_mobile_scope [data-testid="stDownloadButton"] button {
        min-height:40px !important; width:100% !important; border-radius:9px !important;
        font-size:13px !important; padding:5px 8px !important;
      }
    }
    @media (min-width:768px) {
      .st-key-order_list_mobile_scope .order-mobile-label {display:none !important;}
    }
    </style>
    """, unsafe_allow_html=True)
    st.title("Order List")
    with st.container(key="order_list_mobile_scope"):
        search=st.text_input("Search Order Number / Party", key="order_history_search", placeholder="Type order number or party name…")
        page_size = 25
        total_result = one("""SELECT COUNT(*) AS n FROM orders o JOIN parties p ON p.id=o.party_id
            WHERE (:s='' OR CAST(o.order_no AS VARCHAR) LIKE :likeq OR LOWER(p.party_name) LIKE LOWER(:likeq))""",
            {"s": search.strip(), "likeq": f"%{search.strip()}%"})
        total_orders = int((total_result or {}).get("n", 0) or 0)
        total_pages = max(1, (total_orders + page_size - 1) // page_size)
        saved_page = int(st.session_state.get("order_list_page_number", 1) or 1)
        st.session_state["order_list_page_number"] = min(max(saved_page, 1), total_pages)
        page_number = st.number_input("Page", min_value=1, max_value=total_pages,
                                      step=1, key="order_list_page_number")
        st.caption(f"કુલ {total_orders} orders · Page {int(page_number)} / {total_pages} · દરેક પેજમાં {page_size} orders")
        df=q("""SELECT o.id AS "ID",o.order_no AS "Order Number",o.order_date AS "Order Date",
                 p.party_name AS "Party Name",
                 COALESCE(SUM(CASE WHEN o.cancelled=0 AND s.cancelled=0 THEN (CASE WHEN s.ordered_qty
                   - COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)
                   - COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) > 0
                   THEN s.ordered_qty
                   - COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)
                   - COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0)
                   ELSE 0 END) ELSE 0 END),0) AS "Pending Qty",
                 COALESCE(SUM(s.ordered_qty),0) AS Qty,
                 COALESCE(SUM(s.ordered_qty * i.piece_rate * (1-COALESCE(i.discount,0)/100.0)),0) AS Amount,
                 COALESCE(a.agent_name,'') AS "Agent Name",o.cancelled AS Cancelled,
                 CASE WHEN EXISTS (SELECT 1 FROM order_dispatches d
                   JOIN order_item_sizes ds ON ds.id=d.order_size_id
                   JOIN order_items di ON di.id=ds.order_item_id
                   WHERE di.order_id=o.id) THEN 1 ELSE 0 END AS "Has Dispatch"
                 FROM orders o JOIN parties p ON p.id=o.party_id LEFT JOIN agents a ON a.id=p.agent_id
                 LEFT JOIN order_items i ON i.order_id=o.id LEFT JOIN order_item_sizes s ON s.order_item_id=i.id
                 WHERE (:s='' OR CAST(o.order_no AS VARCHAR) LIKE :likeq OR LOWER(p.party_name) LIKE LOWER(:likeq))
                 GROUP BY o.id,o.order_no,o.order_date,p.party_name,a.agent_name,o.cancelled
                 ORDER BY o.order_no DESC LIMIT :page_size OFFSET :page_offset""",{"s":search.strip(),"likeq":f"%{search.strip()}%","page_size":page_size,"page_offset":(int(page_number)-1)*page_size})
        if df.empty:
            st.info("કોઈ Order મળ્યો નથી." if search.strip() else "હજુ કોઈ Order નથી.")
            return
        h=st.columns([1.0,1.1,1.8,.65,.65,1.0,1.25,.75,.95,.85])
        for c, label in zip(h,["Order No.","Order Date","Party Name","Qty","Pending","Amount","Agent Name","Edit","PDF","Delete"]):
            c.markdown(f'<div class="order-list-header"><b>{label}</b></div>',unsafe_allow_html=True)
        for _, row in df.iterrows():
            oid=int(row.get("ID", row.get("id")))
            with st.container(border=True):
                cols=st.columns([1.0,1.1,1.8,.65,.65,1.0,1.25,.75,.95,.85])
                mobile_fields=[
                    ("Order No.", lambda: cols[0].markdown(f"**#{int(row['Order Number'])}**")),
                    ("Order Date", lambda: cols[1].write(str(row["Order Date"])[:10])),
                    ("Party Name", lambda: cols[2].write(str(row["Party Name"]))),
                    ("Total Qty", lambda: cols[3].write(int(row["Qty"]))),
                    ("Pending Qty", lambda: cols[4].write(int(row["Pending Qty"] or 0))),
                    ("Amount", lambda: cols[5].write(f"₹{float(row['Amount'] or 0):,.2f}")),
                    ("Agent Name", lambda: cols[6].write(str(row["Agent Name"] or "—"))),
                ]
                for col_index, (label, render_value) in enumerate(mobile_fields):
                    cols[col_index].markdown(f'<div class="order-mobile-label">{label}</div>',unsafe_allow_html=True)
                    render_value()
                pending_qty=int(row["Pending Qty"] or 0)
                cols[7].markdown('<div class="order-mobile-label">Edit</div>',unsafe_allow_html=True)
                if is_admin() and pending_qty>0 and not int(row["Cancelled"] or 0):
                    if cols[7].button("Edit",key=f"history_edit_{oid}",use_container_width=True):
                        st.session_state["edit_order_id"] = oid
                        # Keep the user on Utilities > Order History / Order List.
                        st.session_state["pending_page"] = "Utilities"
                        st.session_state["top_utilities_submenu"] = "Order History / Order List"
                        st.session_state.pop("top_main_navigation", None)
                        st.rerun()
                else:
                    cols[7].write("—")
                cols[8].markdown('<div class="order-mobile-label">PDF</div>',unsafe_allow_html=True)
                if cols[8].button("PDF", key=f"history_pdf_prepare_{oid}", use_container_width=True):
                    st.session_state["order_list_pdf_id"] = oid
                    st.rerun()
                cols[9].markdown('<div class="order-mobile-label">Delete</div>',unsafe_allow_html=True)
                if is_admin() and not int(row["Has Dispatch"] or 0):
                    if cols[9].button("Delete",key=f"history_delete_{oid}",use_container_width=True):
                        st.session_state["confirm_delete_order_id"]=oid
                else:
                    cols[9].write("Locked" if int(row["Has Dispatch"] or 0) else "—")
        del_id=st.session_state.get("confirm_delete_order_id")
        if is_admin() and del_id and not df.empty and del_id in df["ID"].astype(int).tolist():
            target=df.loc[df["ID"].astype(int)==int(del_id)].iloc[0]
            st.warning(f"Order #{int(target['Order Number'])} delete કરવો છે? આ action પાછું ફેરવી શકાતું નથી.")
            yes,no=st.columns(2)
            if yes.button("Confirm Delete",type="primary",key="history_confirm_delete"):
                dispatched=one("SELECT d.id FROM order_dispatches d JOIN order_item_sizes s ON s.id=d.order_size_id JOIN order_items i ON i.id=s.order_item_id WHERE i.order_id=:id LIMIT 1",{"id":int(del_id)})
                if dispatched:
                    st.error("આ Order માં Dispatch History છે, તેથી સુરક્ષિત રીતે Delete કરી શકાતો નથી.")
                else:
                    try:
                        with engine.begin() as conn:
                            # Remove cancellation child rows explicitly for consistent
                            # behavior on PostgreSQL and SQLite, then remove size/item/order.
                            conn.execute(text("""DELETE FROM order_size_cancellations
                                WHERE order_size_id IN (
                                    SELECT s.id FROM order_item_sizes s
                                    JOIN order_items i ON i.id=s.order_item_id
                                    WHERE i.order_id=:id)"""), {"id": int(del_id)})
                            conn.execute(text("""DELETE FROM order_item_sizes
                                WHERE order_item_id IN (SELECT id FROM order_items WHERE order_id=:id)"""),{"id":int(del_id)})
                            conn.execute(text("DELETE FROM order_items WHERE order_id=:id"),{"id":int(del_id)})
                            deleted=conn.execute(text("DELETE FROM orders WHERE id=:id"),{"id":int(del_id)})
                            if deleted.rowcount != 1:
                                raise ValueError("Order મળ્યો નથી અથવા પહેલેથી delete થયો છે.")
                        st.session_state.pop("confirm_delete_order_id",None)
                        st.success("Order સફળતાપૂર્વક delete થયો.")
                        st.rerun()
                    except Exception as delete_error:
                        st.error(f"Order delete ન થયો: {delete_error}")
            if no.button("Cancel",key="history_cancel_delete"):
                st.session_state.pop("confirm_delete_order_id",None); st.rerun()

        # Generate a single selected order PDF on demand, not one PDF query per row.
        pdf_order_id = st.session_state.get("order_list_pdf_id")
        if pdf_order_id:
            pdfrow = one("SELECT o.*,p.party_name,p.phone_number,p.address,p.city,p.state,p.gst_number,p.reference,p.transport_details,p.transport_gst_number,COALESCE(a.agent_name,'') agent_name FROM orders o JOIN parties p ON p.id=o.party_id LEFT JOIN agents a ON a.id=p.agent_id WHERE o.id=:id", {"id": int(pdf_order_id)})
            if pdfrow:
                pdfrow["packaging"] = ", ".join(json.loads(pdfrow.get("packaging") or "[]")) if str(pdfrow.get("packaging") or "").startswith("[") else str(pdfrow.get("packaging") or "")
                pdfitems = q('SELECT i.sr_no AS "Sr",i.particulars AS "Particulars",i.piece_rate AS "WSP Rate",i.discount AS "Discount",s.size_code AS "Size",s.ordered_qty AS "Qty",(SELECT COALESCE(SUM(d.qty),0) FROM order_dispatches d WHERE d.order_size_id=s.id) AS "Dispatched" FROM order_items i JOIN order_item_sizes s ON s.order_item_id=i.id WHERE i.order_id=:id ORDER BY i.sr_no,s.size_code', {"id": int(pdf_order_id)})
                st.download_button("Download Selected Order PDF", order_pdf_bytes(pdfrow, pdfitems),
                    file_name=order_pdf_filename(pdfrow), mime="application/pdf",
                    key=f"history_pdf_download_{int(pdf_order_id)}")
            else:
                st.warning("આ Order મળ્યો નથી.")
            if st.button("Close PDF", key=f"close_history_pdf_{int(pdf_order_id)}"):
                st.session_state.pop("order_list_pdf_id", None)
                st.rerun()

        # Edit the selected order directly below the list; keep the user on Order List.
        edit_id = st.session_state.get("edit_order_id")
        if is_admin() and edit_id:
            # Fetch independently of the visible search result.
            edit_order = one("SELECT o.id,o.order_no,o.order_date,o.delivery_date,o.packaging,o.gst_type,o.narration,p.party_name,p.phone_number,p.city,p.state,COALESCE(a.agent_name,'') AS agent_name FROM orders o JOIN parties p ON p.id=o.party_id LEFT JOIN agents a ON a.id=p.agent_id WHERE o.id=:id", {"id": int(edit_id)})
            if not edit_order:
                st.warning("Edit માટે પસંદ કરેલો Order મળ્યો નથી અથવા delete થયો છે.")
                if st.button("Close Edit", key="close_missing_order_edit"):
                    st.session_state.pop("edit_order_id", None)
                    st.rerun()
            else:
                st.divider()
                st.subheader(f"Edit Order #{int(edit_order['order_no'])} — Complete Details")
                st.caption(f"Party: {edit_order['party_name']}  |  Order Date: {str(edit_order['order_date'])[:10]}  |  Delivery Date: {str(edit_order.get('delivery_date') or '—')[:10]}  |  Agent: {edit_order.get('agent_name') or '—'}")
                # Show every size line including dispatched/cancelled quantities.
                all_edit_lines = q("""SELECT i.sr_no AS \"Sr No\",i.particulars AS \"SKU Code\",
                    i.piece_rate AS \"WSP Rate\",COALESCE(i.discount,0) AS \"Discount\",
                    s.size_code AS \"Size\",s.ordered_qty AS \"Ordered Qty\",
                    COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0) AS \"Dispatched Qty\",
                    COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) AS \"Cancelled Qty\",
                    CASE WHEN s.cancelled=1 THEN 0 ELSE s.ordered_qty
                      - COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)
                      - COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) END AS \"Pending Qty\"
                    FROM order_items i JOIN order_item_sizes s ON s.order_item_id=i.id
                    WHERE i.order_id=:id ORDER BY i.sr_no, CASE s.size_code WHEN 'M' THEN 1 WHEN 'L' THEN 2 WHEN 'XL' THEN 3 WHEN 'XXL' THEN 4 ELSE 5 END""", {"id": int(edit_id)})
                if not all_edit_lines.empty:
                    st.dataframe(all_edit_lines, use_container_width=True, hide_index=True)
                st.markdown("**નીચે Pending Qty edit કરો. Dispatched / Cancelled Qty સુરક્ષિત રહેશે.**")
                if st.button("Close Edit", key=f"close_order_edit_{int(edit_id)}"):
                    st.session_state.pop("edit_order_id", None)
                    st.rerun()
                with st.container(border=True):
                    page_order_form(int(edit_id))

def page_order_details():
    oid=int(st.session_state.get("selected_order",0)); o=one("SELECT o.*,p.party_name,p.phone_number,p.address,p.city,p.state,p.reference,a.agent_name FROM orders o JOIN parties p ON p.id=o.party_id LEFT JOIN agents a ON a.id=p.agent_id WHERE o.id=:id",{"id":oid})
    if not o: st.error("Order મળ્યો નથી."); return
    st.title(f"Order #{o['order_no']} Details")
    st.write(f"**Party:** {o['party_name']} · **Date:** {o['order_date']} · **Phone:** {o['phone_number']}")
    st.write(f"**Address:** {o['address']}, {o['city']}, {o['state']} · **Agent:** {o['agent_name'] or '-'}")
    df=q("SELECT i.sr_no AS Sr,i.particulars AS Particulars,i.piece_rate AS \"Piece Rate\",i.discount AS Discount,s.size_code AS Size,s.ordered_qty AS Qty,s.cancelled AS Cancelled,(SELECT COALESCE(SUM(d.qty),0) FROM order_dispatches d WHERE d.order_size_id=s.id) AS Dispatched FROM order_items i JOIN order_item_sizes s ON s.order_item_id=i.id WHERE i.order_id=:id ORDER BY i.sr_no,s.size_code",{"id":oid})
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.write("**Additional Order Details:**",o["narration"] or "—")
    df_download(df,f"order_{o['order_no']}_details.csv","Download Order Details CSV")
    pdf=order_pdf_bytes(o,df)
    st.download_button("Download A4 Order PDF",pdf,file_name=order_pdf_filename(o),mime="application/pdf",type="primary")


def pending_report_pdf_bytes(title, df):
    buff = io.BytesIO()
    doc = SimpleDocTemplate(buff, pagesize=landscape(A4), rightMargin=8*mm, leftMargin=8*mm, topMargin=8*mm, bottomMargin=8*mm)
    styles = getSampleStyleSheet()
    story = [Paragraph(title, ParagraphStyle("PendingReportTitle", parent=styles["Title"], alignment=TA_CENTER, fontSize=14)), Spacer(1, 5*mm)]
    if df is None or df.empty:
        story.append(Paragraph("No pending orders found.", styles["BodyText"]))
    else:
        view = df.copy().fillna("")
        headers=list(map(str, view.columns))
        data = [headers] + view.astype(str).values.tolist()
        available=landscape(A4)[0]-16*mm
        weights=[]
        for h in headers:
            hl=h.lower()
            if 'party name' in hl: weights.append(1.55)
            elif 'agent name' in hl: weights.append(1.0)
            elif 'sku' in hl or 'description' in hl or 'details' in hl: weights.append(1.65 if 'details' in hl else 1.35)
            elif 'order date' in hl: weights.append(.95)
            elif 'order no' in hl: weights.append(.8)
            elif hl in ('m','l','xl','xxl'): weights.append(.45)
            else: weights.append(.8)
        total=sum(weights) or 1
        widths=[available*w/total for w in weights]
        wrapped=[]
        for ri,row in enumerate(data):
            wrapped.append([Paragraph(str(v).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'), ParagraphStyle(f'pdfcell{ri}', parent=styles['BodyText'], fontName='Helvetica-Bold' if ri==0 else 'Helvetica', fontSize=7, leading=8, textColor=colors.black, wordWrap='CJK')) for v in row])
        tbl = Table(wrapped, repeatRows=1, colWidths=widths)
        tbl.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#F7F4EA")),("TEXTCOLOR",(0,0),(-1,0),colors.black),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),7),("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#B7C3D0")),("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F2F5F9")])]))
        story.append(tbl)
    doc.build(story)
    return buff.getvalue()


def party_pending_pdf_bytes(party, report, order_meta):
    """Build a party-wise pending PDF with party/transport/GST/packaging details and pending-only totals."""
    buff=io.BytesIO()
    doc=SimpleDocTemplate(buff,pagesize=landscape(A4),rightMargin=10*mm,leftMargin=10*mm,topMargin=10*mm,bottomMargin=10*mm)
    styles=getSampleStyleSheet()
    title_style=ParagraphStyle("PartyPendingTitle",parent=styles["Title"],alignment=TA_CENTER,fontSize=15,leading=18,textColor=colors.HexColor("#173b5c"))
    label_style=ParagraphStyle("PartyPendingLabel",parent=styles["BodyText"],fontSize=8,leading=11)
    story=[Paragraph("PARTY WISE PENDING ORDER REPORT",title_style),Spacer(1,5*mm)]
    def safe(v):
        value="—" if v is None or str(v).strip()=="" else str(v)
        return value.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    party_rows=[
        [Paragraph(f"<b>Party Name:</b> {safe(party.get('party_name'))}",label_style),Paragraph(f"<b>Phone Number:</b> {safe(party.get('phone_number'))}",label_style),Paragraph(f"<b>Address:</b> {safe(party.get('address'))}",label_style)],
        [Paragraph(f"<b>City:</b> {safe(party.get('city'))}",label_style),Paragraph(f"<b>State:</b> {safe(party.get('state'))}",label_style),Paragraph(f"<b>Party GST Number:</b> {safe(party.get('gst_number'))}",label_style)],
        [Paragraph(f"<b>Transport ID:</b> {safe(party.get('transport_gst_number'))}",label_style),Paragraph(f"<b>Transport Name:</b> {safe(party.get('transport_details'))}",label_style),Paragraph(f"<b>Agent Name:</b> {safe(party.get('agent_name'))}",label_style)],
        [Paragraph(f"<b>Reference:</b> {safe(party.get('reference'))}",label_style),Paragraph(f"<b>Packaging Details:</b> {safe(order_meta.get('packaging'))}",label_style),Paragraph(f"<b>GST:</b> {safe(order_meta.get('gst'))}",label_style)],
        [Paragraph(f"<b>Pending Order No.:</b> {safe(order_meta.get('order_numbers'))}",label_style),'',''],
    ]
    info=Table(party_rows,colWidths=[(landscape(A4)[0]-20*mm)/3]*3)
    info.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#F2F6FA")),("BOX",(0,0),(-1,-1),.6,colors.HexColor("#B7C6D6")),("INNERGRID",(0,0),(-1,-1),.35,colors.HexColor("#D4DEE8")),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),7),("RIGHTPADDING",(0,0),(-1,-1),7),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    story.extend([info,Spacer(1,6*mm),Paragraph("PENDING ITEM DETAILS",ParagraphStyle("PendingItemsHeading",parent=styles["Heading2"],fontSize=11,textColor=colors.HexColor("#173b5c")))])
    cols=["Order No.","Order Date","SKU Code","M","L","XL","XXL","Qty","Discount","Amount"]
    data=[[Paragraph(f"<b>{safe(c)}</b>",label_style) for c in cols]]
    for _,r in report.iterrows():
        data.append([safe(r.get(c,"")) for c in cols])
    widths=[19*mm,22*mm,35*mm,12*mm,12*mm,12*mm,12*mm,15*mm,20*mm,25*mm]
    tbl=Table(data,colWidths=widths,repeatRows=1,hAlign="LEFT")
    tbl.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#E8EEF5")),("TEXTCOLOR",(0,0),(-1,0),colors.HexColor("#173b5c")),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#B7C3D0")),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ALIGN",(3,1),(-1,-1),"RIGHT"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F5F7FA")]),("FONTSIZE",(0,0),(-1,-1),7),("LEFTPADDING",(0,0),(-1,-1),5),("RIGHTPADDING",(0,0),(-1,-1),5),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    story.extend([tbl,Spacer(1,5*mm)])
    total_qty=int(pd.to_numeric(report["Qty"],errors="coerce").fillna(0).sum())
    total_amount=float(pd.to_numeric(report["Amount"],errors="coerce").fillna(0).sum())
    totals=Table([[Paragraph(f"<b>Total SKU Qty:</b> {total_qty}",label_style),Paragraph(f"<b>Total Amount:</b> ₹{total_amount:,.2f}",label_style)]],colWidths=[90*mm,90*mm])
    totals.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#EAF1F8")),("BOX",(0,0),(-1,-1),.6,colors.HexColor("#B7C6D6")),("LEFTPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8)]))
    story.append(totals)
    doc.build(story)
    return buff.getvalue()



def professional_report_pdf_bytes(title, info_pairs, report, total_items=None):
    """Consistent A4 landscape report with a business information header and totals footer."""
    buff=io.BytesIO()
    doc=SimpleDocTemplate(buff,pagesize=landscape(A4),rightMargin=10*mm,leftMargin=10*mm,topMargin=9*mm,bottomMargin=9*mm)
    styles=getSampleStyleSheet()
    heading=ParagraphStyle('ProfessionalReportHeading',parent=styles['Title'],alignment=TA_CENTER,fontSize=15,leading=18,textColor=colors.HexColor('#173b5c'))
    small=ParagraphStyle('ProfessionalReportInfo',parent=styles['BodyText'],fontSize=8,leading=11)
    story=[Paragraph(title,heading),Spacer(1,4*mm)]
    if info_pairs:
        info_data=[]
        for i in range(0,len(info_pairs),3):
            row=[]
            for label,value in info_pairs[i:i+3]:
                val='—' if value is None or str(value).strip()=='' else str(value)
                val=val.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
                row.append(Paragraph(f'<b>{label}:</b> {val}',small))
            while len(row)<3: row.append('')
            info_data.append(row)
        info=Table(info_data,colWidths=[(landscape(A4)[0]-20*mm)/3]*3)
        info.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#F2F6FA')),('BOX',(0,0),(-1,-1),.6,colors.HexColor('#B7C6D6')),('INNERGRID',(0,0),(-1,-1),.35,colors.HexColor('#D4DEE8')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
        story.extend([info,Spacer(1,5*mm)])
    if report is None or report.empty:
        story.append(Paragraph('No records found.',styles['BodyText']))
    else:
        view=report.copy().fillna('')
        headers=list(map(str,view.columns)); data=[[Paragraph(f'<b>{h}</b>',small) for h in headers]]
        for _,row in view.iterrows():
            data.append([Paragraph(str(v).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'),small) for v in row.tolist()])
        available=landscape(A4)[0]-20*mm
        widths=[available/len(headers)]*len(headers)
        tbl=Table(data,repeatRows=1,colWidths=widths)
        tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8EEF5')),('TEXTCOLOR',(0,0),(-1,0),colors.HexColor('#173b5c')),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#B7C3D0')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ALIGN',(0,0),(-1,-1),'CENTER'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F5F7FA')]),('FONTSIZE',(0,0),(-1,-1),7),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.append(tbl)
    if total_items:
        story.append(Spacer(1,5*mm))
        total_data=[[Paragraph(f'<b>{k}:</b> {v}',small) for k,v in total_items]]
        totals=Table(total_data,colWidths=[(landscape(A4)[0]-20*mm)/len(total_items)]*len(total_items))
        totals.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#EAF1F8')),('BOX',(0,0),(-1,-1),.6,colors.HexColor('#B7C6D6')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
        story.append(totals)
    doc.build(story)
    return buff.getvalue()

def render_pdf_preview(pdf_bytes, key="pdf_preview", height=650):
    """Render a real inline PDF preview in the Streamlit page."""
    encoded = base64.b64encode(pdf_bytes).decode("ascii")
    html = f"""
    <div style="width:100%;border:1px solid #d5dee8;border-radius:10px;overflow:hidden;background:#f4f6f9">
      <iframe title="PDF Preview" src="data:application/pdf;base64,{encoded}"
        width="100%" height="{int(height)}" style="border:0;display:block"
        type="application/pdf"></iframe>
    </div>
    """
    st.components.v1.html(html, height=int(height)+8, scrolling=True)


def _pending_raw():
    df=q("""SELECT p.party_name AS "Party Name",COALESCE(a.agent_name,'—') AS "Agent Name",
      o.order_no AS "Order No.",o.order_date AS "Order Date",i.particulars AS "SKU Code",
      s.size_code AS "Size",s.ordered_qty AS "Order Qty",i.piece_rate AS "Rate",
      i.discount AS "Discount",o.narration AS "Details",
      COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0) AS "Dispatched",
      COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) AS "Cancelled Qty"
      FROM orders o JOIN parties p ON p.id=o.party_id LEFT JOIN agents a ON a.id=p.agent_id
      JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id
      WHERE o.cancelled=0 AND s.cancelled=0 ORDER BY p.party_name,o.order_no DESC,i.sr_no,s.size_code""")
    if not df.empty:
        for col in ('Order Qty','Dispatched','Cancelled Qty','Rate','Discount'):
            df[col]=pd.to_numeric(df[col],errors='coerce').fillna(0)
        df['Pending']=(df['Order Qty']-df['Dispatched']-df['Cancelled Qty']).clip(lower=0).astype(int)
        df=df[df['Pending']>0].copy()
    return df


def _pending_report_rows(raw, show_party=False):
    columns=(['Party Name'] if show_party else [])+['Order No.','Order Date','SKU Code','M','L','XL','XXL','Qty','Discount','Amount','Details']
    if raw.empty: return pd.DataFrame(columns=columns)
    work=raw.copy()
    work['Size']=work['Size'].astype(str).str.upper().str.strip()
    work['Amount']=((work['Rate']*work['Pending'])*(1-work['Discount']/100)).round(2)
    work['Order Date']=pd.to_datetime(work['Order Date'],errors='coerce').dt.strftime('%d-%m-%Y').fillna('')
    idx=['Party Name','Order No.','Order Date','SKU Code','Discount','Details']
    grouped=work.groupby(idx,dropna=False,sort=False)
    rows=[]
    for key,g in grouped:
        row=dict(zip(idx,key))
        for sz in ('M','L','XL','XXL'):
            row[sz]=int(g.loc[g['Size']==sz,'Pending'].sum())
        other=g.loc[~g['Size'].isin(['M','L','XL','XXL'])]
        if not other.empty:
            row['Details']=str(row['Details'] or '')+' | '+', '.join(f"{r['Size']}: {int(r['Pending'])}" for _,r in other.iterrows())
        row['Qty']=int(g['Pending'].sum())
        row['Amount']=round(float(g['Amount'].sum()),2)
        rows.append(row)
    return pd.DataFrame(rows).reindex(columns=columns).sort_values(['Order No.'],ascending=False).reset_index(drop=True)


def page_dispatch(view='dispatch'):
    labels={'dispatch':'Pending to Dispatch Order','party':'Party Wise Pending Report',
            'agent':'Agent Wise Pending Report','sku':'SKU Wise Pending Report'}
    st.title(labels.get(view,'Pending to Dispatch Order'))
    if view == 'dispatch' and str(current_user().get('role','staff')).lower() == 'staff':
        st.error('Staff ને Pending to Dispatch Order કરવાની પરવાનગી નથી.')
        return
    if view=='dispatch':
        parties=q("""SELECT DISTINCT p.id,p.party_name,p.city,COALESCE(a.agent_name,'') agent_name
          FROM parties p LEFT JOIN agents a ON a.id=p.agent_id JOIN orders o ON o.party_id=p.id
          JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id
          WHERE o.cancelled=0 AND s.cancelled=0 AND s.ordered_qty >
          COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)+
          COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0)
          ORDER BY p.party_name""")
        if parties.empty:
            st.success('હાલ કોઈ Party નો Order dispatch માટે pending નથી.')
            return
        options=parties.id.astype(int).tolist()
        pid=st.selectbox('Select Party',options,index=None,placeholder='Select Party',format_func=lambda v: str(parties.loc[parties.id.astype(int)==v,'party_name'].iloc[0]),key='dispatch_party_select')
        if pid is None:
            st.info('Please select a Party to view its pending orders.')
            return
        party=parties.loc[parties.id.astype(int)==pid].iloc[0]
        st.caption(f"Agent: {party.get('agent_name', '') or '—'} · City: {party.get('City', party.get('city', '')) or '—'}")

        # Direct PDF download for the selected party; do not render an on-screen preview table.
        party_pending=_pending_raw()
        party_pending=party_pending[party_pending['Party Name'].astype(str)==str(party['party_name'])].copy()
        party_report=_pending_report_rows(party_pending,show_party=False)
        if party_report.empty:
            st.info('આ Party માટે હાલ કોઈ Pending Order નથી.')
        else:
            safe_party=''.join(ch if ch.isalnum() or ch in ('-','_') else '_' for ch in str(party['party_name'])).strip('_') or 'Party'
            party_pdf=pending_report_pdf_bytes(f"Pending Orders - {party['party_name']}",party_report[['Order No.','Order Date','SKU Code','M','L','XL','XXL','Qty','Discount','Amount']])
            st.download_button('Pending Order Download PDF',party_pdf,file_name=f"Pending_Orders_{safe_party}.pdf",mime='application/pdf',key=f'party_pending_dispatch_pdf_{int(pid)}',use_container_width=True)
        df=q("""SELECT o.order_no AS "Order No.",o.order_date AS "Order Date",
           i.particulars AS "SKU Code",s.size_code AS "Size",s.id AS size_id,
           s.ordered_qty AS "Order Qty",o.narration AS Details,
           COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0) AS "dispatched",
           COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) AS cancelled_qty
           FROM orders o JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id
           WHERE o.party_id=:pid AND o.cancelled=0 AND s.cancelled=0
           ORDER BY o.order_no DESC,i.sr_no,s.size_code""",{'pid':int(pid)})
        # Resolve SQL alias names safely across PostgreSQL/SQLite drivers.
        _dispatch_col_map={str(c).strip().lower():c for c in df.columns}
        _dispatched_col=_dispatch_col_map.get("dispatched")
        _cancelled_col=_dispatch_col_map.get("cancelled_qty")
        if _dispatched_col is None:
            df["__dispatched_qty"]=0
            _dispatched_col="__dispatched_qty"
        if _cancelled_col is None:
            df["__cancelled_qty"]=0
            _cancelled_col="__cancelled_qty"
        df['Pending Qty']=(pd.to_numeric(df['Order Qty'],errors='coerce').fillna(0)-pd.to_numeric(df[_dispatched_col],errors='coerce').fillna(0)-pd.to_numeric(df[_cancelled_col],errors='coerce').fillna(0)).clip(lower=0).astype(int)
        df=df[df['Pending Qty']>0].copy()
        # Responsive table on desktop and labelled, touch-friendly fields on mobile.
        st.markdown("""<style>
        .dispatch-table-head{display:grid;grid-template-columns:1.0fr 1.05fr 1.0fr .62fr .75fr .7fr .65fr;gap:8px;padding:9px 10px;background:#173b5c;color:#fff;border-radius:8px 8px 0 0;font-weight:700;font-size:13px;}
        div[class*="st-key-dispatch_piece_row_"]{border:1px solid #d4deea!important;border-radius:0!important;background:#fff!important;padding:9px 10px!important;margin:0!important;}
        div[class*="st-key-dispatch_piece_row_"] [data-testid="stVerticalBlock"]{gap:.35rem!important;}
        div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"]{gap:8px!important;align-items:center!important;}
        div[class*="st-key-dispatch_piece_row_"] [data-testid="column"]{min-width:0!important;}
        div[class*="st-key-dispatch_piece_row_"] [data-testid="stMarkdownContainer"] p{margin:0!important;color:#172b43!important;font-size:13px!important;}
        div[class*="st-key-dispatch_piece_row_"] [data-testid="stWidgetLabel"] label{font-size:12px!important;font-weight:650!important;color:#29445f!important;}
        div[class*="st-key-dispatch_piece_row_"] input{min-height:38px!important;color:#172b43!important;}
        .dispatch-mobile-meta{display:none;}
        @media(max-width:1100px){
          .dispatch-table-head{display:none!important;}
          div[class*="st-key-dispatch_piece_row_"]{border:1px solid #cbd8e8!important;border-radius:12px!important;margin:0 0 12px!important;padding:12px!important;background:#fff!important;box-shadow:0 3px 12px rgba(19,43,74,.08)!important;}
          .dispatch-mobile-meta{display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr)!important;column-gap:16px!important;row-gap:12px!important;padding:0 0 12px!important;margin:0 0 8px!important;border-bottom:1px solid #e6edf5!important;}
          .dispatch-mobile-meta .meta-cell{min-width:0!important;display:flex!important;flex-direction:column!important;gap:4px!important;}
          .dispatch-mobile-meta .meta-label{font-size:12px!important;font-weight:750!important;letter-spacing:.15px!important;color:#52657d!important;line-height:1.2!important;}
          .dispatch-mobile-meta .meta-value{font-size:16px!important;font-weight:650!important;color:#172b43!important;line-height:1.3!important;overflow-wrap:anywhere!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"]{display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;gap:6px!important;align-items:center!important;width:100%!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="column"],
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]{min-width:0!important;flex-grow:0!important;flex-shrink:0!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(-n+4),
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(-n+4){display:none!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(n+5),
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(n+5){flex:1 1 0!important;width:33.333%!important;max-width:33.333%!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(6) [data-testid="stMarkdownContainer"],
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(6) [data-testid="stMarkdownContainer"]{text-align:center!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(6) p,
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(6) p{font-size:14px!important;font-weight:700!important;white-space:nowrap!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stCheckbox"]{min-height:44px!important;display:flex!important;align-items:center!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stCheckbox"] label{min-height:42px!important;font-size:13px!important;font-weight:750!important;display:flex!important;align-items:center!important;gap:6px!important;white-space:nowrap!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(7) [data-testid="stCheckbox"] label,
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(7) [data-testid="stCheckbox"] label *,
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(7) [data-testid="stCheckbox"] label,
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(7) [data-testid="stCheckbox"] label *{color:#d62828!important;}
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(5) [data-testid="stCheckbox"] label,
          div[class*="st-key-dispatch_piece_row_"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(5) [data-testid="stCheckbox"] label{color:#173b5c!important;}
        }
        </style>""",unsafe_allow_html=True)
        st.markdown('<div class="dispatch-table-head"><div>Order No.</div><div>Order Date</div><div>SKU Code</div><div>Size</div><div>Dispatch</div><div>Order Qty</div><div>Cancel</div></div>',unsafe_allow_html=True)
        selected=[]
        for _,r in df.iterrows():
            size_id=int(r['size_id']); pending=int(r['Pending Qty'])
            for piece in range(pending):
                token=f'{pid}_{size_id}_{piece}'
                dispatch_key=f'piece_dispatch_{token}'; cancel_key=f'piece_cancel_{token}'
                dispatch_checked=bool(st.session_state.get(dispatch_key,False))
                cancel_checked=bool(st.session_state.get(cancel_key,False))
                with st.container(key=f'dispatch_piece_row_{token}',border=False):
                    order_date_text=pd.to_datetime(r["Order Date"]).strftime("%d-%m-%Y")
                    st.markdown(
                        f'<div class="dispatch-mobile-meta">'
                        f'<div class="meta-cell"><span class="meta-label">Order No.</span><span class="meta-value">{r["Order No."]}</span></div>'
                        f'<div class="meta-cell"><span class="meta-label">Order Date</span><span class="meta-value">{order_date_text}</span></div>'
                        f'<div class="meta-cell"><span class="meta-label">SKU Code</span><span class="meta-value">{r["SKU Code"]}</span></div>'
                        f'<div class="meta-cell"><span class="meta-label">Size</span><span class="meta-value">{r["Size"]}</span></div>'
                        f'</div>',unsafe_allow_html=True)
                    cells=st.columns([1.0,1.05,1.0,.62,.75,.7,.65])
                    cells[0].markdown(f'**Order No.**  \n{r["Order No."]}')
                    cells[1].markdown(f'**Order Date**  \n{pd.to_datetime(r["Order Date"]).strftime("%d-%m-%Y")}')
                    cells[2].markdown(f'**SKU Code**  \n{r["SKU Code"]}')
                    cells[3].markdown(f'**Size**  \n{r["Size"]}')
                    if not cancel_checked:
                        dispatch_checked=cells[4].checkbox('Dispatch',key=dispatch_key)
                    else:
                        cells[4].markdown('**Dispatch**  \n—')
                    cells[5].markdown("**Order Qty**  \n1 Pcs")
                    if not dispatch_checked:
                        cancel_checked=cells[6].checkbox('Cancel',key=cancel_key)
                    else:
                        cells[6].markdown('**Cancel**  \n—')
                    if dispatch_checked or cancel_checked:
                        selected.append((size_id,str(r['Size']),'','', 'dispatch' if dispatch_checked else 'cancel',token))
        # One Bill No. and one Details entry apply to every selected dispatch row,
        # even when the selection contains multiple Order Forms / SKUs.
        st.markdown("#### Dispatch Information")
        info_cols=st.columns([1.0,1.5,1.5])
        dispatch_date_selected=info_cols[0].date_input(
            "Delivery / Dispatch Date", value=date.today(), key=f'dispatch_date_{int(pid)}')
        shared_bill_no=info_cols[1].text_input(
            "Bill No.", key=f'dispatch_shared_bill_{int(pid)}')
        shared_details=info_cols[2].text_input(
            "Details", key=f'dispatch_shared_details_{int(pid)}')

        # Apply the same Bill No. and Details to every selected dispatched piece.
        selected_with_details=[]
        for size_id,sz,_bill,_detail,action,token in selected:
            bill=shared_bill_no.strip() if action=='dispatch' else ''
            detail=shared_details.strip()
            selected_with_details.append((size_id,sz,bill,detail,action,token))
        selected=selected_with_details
        if st.button('Save to Dispatched',type='primary',use_container_width=True,key='save_to_dispatched'):
            if not selected:
                st.info('પહેલાં Dispatch અથવા Cancel checkbox પસંદ કરો.')
            else:
                try:
                    with engine.begin() as conn:
                        counts={}
                        for size_id,sz,invoice_no,details,action,token in selected:
                            counts[size_id]=counts.get(size_id,0)+1
                        for size_id,count in counts.items():
                            # PostgreSQL locks the size row during this transaction.
                            lock=' FOR UPDATE' if engine.dialect.name=='postgresql' else ''
                            record=conn.execute(text('SELECT ordered_qty,cancelled FROM order_item_sizes WHERE id=:id'+lock),{'id':size_id}).mappings().first()
                            if not record or int(record['cancelled']): raise ValueError('આ Order size હવે pending નથી.')
                            sent=conn.execute(text('SELECT COALESCE(SUM(qty),0) FROM order_dispatches WHERE order_size_id=:id'),{'id':size_id}).scalar()
                            cancelled=conn.execute(text('SELECT COALESCE(SUM(qty),0) FROM order_size_cancellations WHERE order_size_id=:id'),{'id':size_id}).scalar()
                            if count>int(record['ordered_qty'])-int(sent)-int(cancelled):
                                raise ValueError('Pending Qty બદલાઈ ગઈ છે. Refresh કરીને ફરીથી પસંદ કરો.')
                        for size_id,sz,invoice_no,details,action,token in selected:
                            if action=='dispatch':
                                conn.execute(text("INSERT INTO order_dispatches(order_size_id,dispatched_size,qty,dispatch_date,details,invoice_number) VALUES(:id,:size,1,:date,:details,:invoice)"),{'id':size_id,'size':sz,'date':dispatch_date_selected,'details':details,'invoice':invoice_no.strip()})
                            else:
                                conn.execute(text('INSERT INTO order_size_cancellations(order_size_id,qty,details) VALUES(:id,1,:details)'),{'id':size_id,'details':details})
                    for key in list(st.session_state):
                        if key.startswith(('piece_dispatch_','piece_cancel_','piece_details_','piece_invoice_','dispatch_group_bill_','dispatch_group_details_','dispatch_shared_bill_','dispatch_shared_details_')): st.session_state.pop(key,None)
                    st.session_state.pop('dispatch_party_select',None)
                    st.success('Selected pieces Dispatched / Cancelled માં save થયા.')
                    st.rerun()
                except Exception as exc:
                    st.error(f'Save ન થયું: {exc}')
        return

    raw=_pending_raw()
    if view=='party':
        parties=q('SELECT id,party_name FROM parties ORDER BY party_name')
        options=['All Parties']+parties['party_name'].dropna().unique().tolist()
        chosen=st.selectbox('Select Party',options,key='party_pending_report_filter')
        if chosen!='All Parties': raw=raw[raw['Party Name']==chosen].copy()
        show_party=chosen=='All Parties'
        filename='shubhvastra_party_pending_report.pdf'
    elif view=='agent':
        agents=q('SELECT agent_name FROM agents ORDER BY agent_name')
        agent_options=agents['agent_name'].dropna().unique().tolist() if not agents.empty else []
        if not agent_options:
            st.info('Agent Master માં કોઈ Agent ઉપલબ્ધ નથી.')
            return
        chosen_agent=st.selectbox('Select Agent',agent_options,key='agent_pending_report_filter')
        raw=raw[raw['Agent Name']==chosen_agent].copy()
        pending_parties=sorted(raw['Party Name'].dropna().astype(str).unique().tolist()) if not raw.empty else []
        party_options=[f'All {chosen_agent} Parties']+pending_parties
        chosen_party=st.selectbox('Select Party',party_options,key='agent_pending_party_filter')
        if chosen_party!=f'All {chosen_agent} Parties':
            raw=raw[raw['Party Name']==chosen_party]
        show_party=True
        filename='shubhvastra_agent_pending_report.pdf'
    else:
        skus=sorted(raw['SKU Code'].dropna().astype(str).unique().tolist()) if not raw.empty else []
        chosen=st.multiselect('Select Pending SKU Codes',skus,default=[],placeholder='All Pending SKUs',key='sku_pending_report_filter')
        if chosen: raw=raw[raw['SKU Code'].astype(str).isin(chosen)]
        show_party=True
        filename='shubhvastra_sku_pending_report.pdf'
    shown=_pending_report_rows(raw,show_party=show_party)
    if shown.empty:
        st.info('No pending orders found for the selected filter.')
    else:
        st.dataframe(shown,use_container_width=True,hide_index=True,
                     column_config={c:st.column_config.Column(c,alignment="center") for c in shown.columns})
        total_pending_qty=int(pd.to_numeric(shown["Qty"],errors="coerce").fillna(0).sum())
        total_pending_amount=float(pd.to_numeric(shown["Amount"],errors="coerce").fillna(0).sum())
        total_cols=st.columns(2)
        total_cols[0].metric("Total SKU Qty", f"{total_pending_qty:,} Pcs")
        total_cols[1].metric("Total Amount", f"₹{total_pending_amount:,.2f}")
        if view in ("party","agent"):
            dl_report=st.columns(2)
            if view=='agent':
                agent_pdf=professional_report_pdf_bytes(
                    f"AGENT WISE PENDING REPORT - {chosen_agent}",
                    [('Agent Name',chosen_agent),('Selected Party',chosen_party if chosen_party!=f'All {chosen_agent} Parties' else 'All Parties'),('Report Date',date.today().strftime('%d-%m-%Y'))],
                    shown,
                    [('Total Pending Qty',f"{int(shown['Qty'].sum())} Pcs"),('Total Pending Amount',f"₹{float(shown['Amount'].sum()):,.2f}")])
                dl_report[0].download_button("Download PDF",agent_pdf,file_name=f"{chosen_agent}_pending_report.pdf",mime="application/pdf",key="agent_pending_report_pdf_single",use_container_width=True)
                agent_csv=shown.copy(); agent_csv.insert(0,'Agent Name',chosen_agent)
                dl_report[1].download_button("Download CSV Excel Sheet",agent_csv.to_csv(index=False).encode("utf-8-sig"),file_name=filename.replace(".pdf",".csv"),mime="text/csv",key=f"{view}_pending_report_csv",use_container_width=True)
            elif chosen=='All Parties':
                dl_report[0].download_button("Download PDF",pending_report_pdf_bytes(labels[view],shown),file_name=filename,mime="application/pdf",key=f"{view}_pending_report_pdf",use_container_width=True)
                dl_report[1].download_button("Download CSV Excel Sheet",shown.to_csv(index=False).encode("utf-8-sig"),file_name=filename.replace(".pdf",".csv"),mime="text/csv",key=f"{view}_pending_report_csv",use_container_width=True)
        if view=='sku':
            sku_csv=shown.to_csv(index=False).encode('utf-8-sig')
            sku_pdf=pending_report_pdf_bytes('SKU Wise Pending Report',shown)
            dl=st.columns(2)
            dl[0].download_button('Download Pending SKU CSV',sku_csv,file_name='shubhvastra_sku_pending_report.csv',mime='text/csv',key='sku_pending_report_csv',use_container_width=True)
            dl[1].download_button('Download Pending SKU PDF',sku_pdf,file_name='shubhvastra_sku_pending_report.pdf',mime='application/pdf',key='sku_pending_report_pdf',use_container_width=True)
        if view=='sku':
            sku_size_summary=shown.groupby('SKU Code',dropna=False)[['M','L','XL','XXL','Qty']].sum().reset_index()
            st.subheader('SKU Wise Pending Size Total')
            st.dataframe(sku_size_summary,use_container_width=True,hide_index=True)
            st.caption('Selected SKU(s) pending size-wise total and total pieces — manufacturing check.')
            size_csv=sku_size_summary.to_csv(index=False).encode('utf-8-sig')
            size_pdf=pending_report_pdf_bytes('SKU Wise Pending Size Total',sku_size_summary)
            dl=st.columns(2)
            dl[0].download_button('Download Size Total CSV',size_csv,file_name='shubhvastra_sku_pending_size_total.csv',mime='text/csv',key='sku_size_total_csv',use_container_width=True)
            dl[1].download_button('Download Size Total PDF',size_pdf,file_name='shubhvastra_sku_pending_size_total.pdf',mime='application/pdf',key='sku_size_total_pdf',use_container_width=True)
        if view=='party' and chosen!='All Parties':
            party_row=one("SELECT p.id,p.party_name,p.phone_number,p.address,p.city,p.state,p.gst_number,p.reference,p.transport_details,p.transport_gst_number,COALESCE(a.agent_name,'') AS agent_name FROM parties p LEFT JOIN agents a ON a.id=p.agent_id WHERE p.party_name=:name ORDER BY p.id LIMIT 1",{"name":chosen})
            if party_row:
                meta_rows=q("""SELECT DISTINCT o.order_no,o.packaging,o.gst_type FROM orders o JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id WHERE o.party_id=:pid AND o.cancelled=0 AND s.cancelled=0 AND s.ordered_qty>COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)+COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) ORDER BY o.order_no DESC""",{"pid":int(party_row['id'])})
                order_numbers=', '.join(str(int(x)) for x in meta_rows['order_no'].tolist()) if not meta_rows.empty else ''
                packaging_values=[]; gst_values=[]
                for _,mr in meta_rows.iterrows():
                    try:
                        pv=json.loads(mr.get('packaging') or '[]')
                        if isinstance(pv,list): packaging_values.extend(str(x) for x in pv if str(x).strip())
                        elif pv: packaging_values.append(str(pv))
                    except (ValueError,TypeError):
                        if mr.get('packaging'): packaging_values.append(str(mr.get('packaging')))
                    if str(mr.get('gst_type') or '').strip(): gst_values.append(str(mr.get('gst_type')))
                order_meta={"order_numbers":order_numbers,"packaging":', '.join(dict.fromkeys(packaging_values)),"gst":', '.join(dict.fromkeys(gst_values))}
                party_pdf=party_pending_pdf_bytes(dict(party_row),shown,order_meta)
                safe_party=''.join(ch if ch.isalnum() or ch in ('-','_') else '_' for ch in str(chosen)).strip('_') or 'Party'
                safe_orders='_'.join(str(int(x)) for x in meta_rows['order_no'].tolist()) or 'Order'
                party_filename=f"{safe_orders}_pending_order_{safe_party}.pdf"
                dl_report[0].download_button('Download PDF',party_pdf,file_name=party_filename,mime='application/pdf',key='party_pending_pdf_custom',use_container_width=True)
                with st.expander("PDF Preview — Party Wise Pending Report", expanded=True):
                    render_pdf_preview(party_pdf, key="party_pending_pdf_preview", height=620)
                party_csv=shown.copy()
                party_csv.insert(0,'Party Name',party_row.get('party_name',''))
                party_csv.insert(1,'Phone Number',party_row.get('phone_number',''))
                party_csv.insert(2,'Address',party_row.get('address',''))
                party_csv.insert(3,'City',party_row.get('city',''))
                party_csv.insert(4,'State',party_row.get('state',''))
                party_csv.insert(5,'Party GST Number',party_row.get('gst_number',''))
                party_csv.insert(6,'Reference',party_row.get('reference',''))
                agent_row=one("SELECT a.agent_name FROM parties p LEFT JOIN agents a ON a.id=p.agent_id WHERE p.id=:id",{'id':int(party_row['id'])}) or {}
                party_csv.insert(7,'Agent Name',agent_row.get('agent_name',''))
                party_csv['Transport Name']=party_row.get('transport_details','')
                party_csv['Transport ID']=party_row.get('transport_gst_number','')
                party_csv['Total Pending Qty']=int(shown['Qty'].sum())
                party_csv['Total Pending Amount']=round(float(shown['Amount'].sum()),2)
                dl_report[1].download_button('Download CSV Excel Sheet',party_csv.to_csv(index=False).encode('utf-8-sig'),file_name=party_filename.replace('.pdf','.csv'),mime='text/csv',key='party_pending_report_csv_custom',use_container_width=True)
            else:
                st.download_button('Download PDF',pending_report_pdf_bytes(labels[view],shown),file_name=filename,mime='application/pdf',key=f'{view}_pending_pdf',use_container_width=True)
        else:
            st.download_button('Download PDF',pending_report_pdf_bytes(labels[view],shown),file_name=filename,mime='application/pdf',key=f'{view}_pending_pdf',use_container_width=True)



def _size_columns_report(df, group_cols, size_col='Size', qty_col='Dispatched Qty'):
    """Aggregate size quantities into M/L/XL/XXL columns without losing report grouping."""
    cols=list(group_cols)+['M','L','XL','XXL']
    if df is None or df.empty:
        return pd.DataFrame(columns=cols)
    work=df.copy()
    work[size_col]=work[size_col].astype(str).str.upper().str.strip()
    work[qty_col]=pd.to_numeric(work[qty_col],errors='coerce').fillna(0)
    out=[]
    for key,g in work.groupby(list(group_cols),dropna=False,sort=False):
        if not isinstance(key,tuple): key=(key,)
        row=dict(zip(group_cols,key))
        for sz in ('M','L','XL','XXL'):
            row[sz]=int(g.loc[g[size_col]==sz,qty_col].sum())
        # Keep uncommon sizes visible in a final Details field only if they occur.
        other=g.loc[~g[size_col].isin(['M','L','XL','XXL'])]
        if not other.empty:
            row['Other Sizes']=', '.join(f"{r[size_col]}: {int(r[qty_col])}" for _,r in other.iterrows())
        out.append(row)
    result=pd.DataFrame(out)
    if 'Other Sizes' in result.columns: cols.append('Other Sizes')
    return result.reindex(columns=cols)

def page_dispatched_details(view='party'):
    """Show saved dispatch transactions by party or agent, with PDF export."""
    title = 'Party Wise Dispatched History' if view == 'party' else 'Agent Wise Dispatched History'
    st.title(title)
    base = q("""SELECT p.party_name AS "Party Name",p.phone_number AS "Phone Number",p.address AS "Address",p.city AS "City",p.state AS "State",p.gst_number AS "Party GST Number",p.reference AS "Reference",p.transport_details AS "Transport Name",p.transport_gst_number AS "Transport ID",COALESCE(a.agent_name,'—') AS "Agent Name",
        o.order_no AS "Order No.",o.order_date AS "Order Date",d.dispatch_date AS "Dispatch Date",
        i.particulars AS "SKU Code",d.dispatched_size AS "Size",d.qty AS "Dispatched Qty",i.piece_rate AS Rate,COALESCE(i.discount,0) AS Discount,
        d.invoice_number AS "Invoice No.",d.details AS "Dispatch Details"
        FROM order_dispatches d
        JOIN order_item_sizes s ON s.id=d.order_size_id
        JOIN order_items i ON i.id=s.order_item_id
        JOIN orders o ON o.id=i.order_id
        JOIN parties p ON p.id=o.party_id
        LEFT JOIN agents a ON a.id=p.agent_id
        ORDER BY d.dispatch_date DESC,o.order_no DESC,p.party_name,i.particulars,d.dispatched_size""")
    if base.empty:
        st.info('હજુ સુધી કોઈ dispatched history ઉપલબ્ધ નથી.')
        return
    for col in ('Order Date','Dispatch Date'):
        base[col] = pd.to_datetime(base[col], errors='coerce').dt.strftime('%d-%m-%Y').fillna('')
    if view == 'party':
        parties = sorted(base['Party Name'].dropna().astype(str).unique().tolist())
        chosen = st.selectbox('Select Party', parties, key='dispatched_history_party')
        shown = base[base['Party Name'] == chosen].copy()
        filename = 'shubhvastra_party_dispatched_history.pdf'
    else:
        agents = sorted(base.loc[base['Agent Name'] != '—', 'Agent Name'].dropna().astype(str).unique().tolist())
        if not agents:
            st.info('Dispatched history માટે કોઈ Agent જોડાયેલો નથી.')
            return
        chosen = st.selectbox('Select Agent', agents, key='dispatched_history_agent')
        shown = base[base['Agent Name'] == chosen].copy()
        filename = 'shubhvastra_agent_dispatched_history.pdf'
        party_options = ['All Parties'] + sorted(shown['Party Name'].dropna().astype(str).unique().tolist())
        chosen_party = st.selectbox('Select Party', party_options, key='dispatched_history_agent_party')
        if chosen_party != 'All Parties':
            shown = shown[shown['Party Name'] == chosen_party].copy()
            filename = 'shubhvastra_agent_party_dispatched_history.pdf'
    group_cols=['Party Name','Agent Name','Order No.','Order Date','SKU Code']
    report=_size_columns_report(shown,group_cols)
    extra=shown.groupby(group_cols,dropna=False,sort=False).agg({
        'Dispatch Date':lambda x:', '.join(dict.fromkeys(str(v) for v in x if str(v))),
        'Invoice No.':lambda x:', '.join(dict.fromkeys(str(v) for v in x if str(v))),
        'Dispatch Details':lambda x:' | '.join(dict.fromkeys(str(v) for v in x if str(v)))
    }).reset_index()
    report=report.merge(extra,on=group_cols,how='left')
    amount_by_group=shown.copy()
    amount_by_group['Dispatched Qty']=pd.to_numeric(amount_by_group['Dispatched Qty'],errors='coerce').fillna(0)
    amount_by_group['Rate']=pd.to_numeric(amount_by_group['Rate'],errors='coerce').fillna(0)
    amount_by_group['Discount']=pd.to_numeric(amount_by_group['Discount'],errors='coerce').fillna(0)
    amount_by_group['Dispatched Amount']=amount_by_group['Dispatched Qty']*amount_by_group['Rate']*(1-amount_by_group['Discount']/100)
    amount_summary=amount_by_group.groupby(group_cols,dropna=False,sort=False).agg({
        'Dispatched Qty':'sum','Dispatched Amount':'sum'
    }).reset_index()
    report=report.merge(amount_summary,on=group_cols,how='left')
    report['Dispatched Qty']=pd.to_numeric(report['Dispatched Qty'],errors='coerce').fillna(0).astype(int)
    report['Dispatched Amount']=pd.to_numeric(report['Dispatched Amount'],errors='coerce').fillna(0).round(2)
    display_cols=group_cols+['Dispatch Date','Invoice No.','Dispatch Details','M','L','XL','XXL','Dispatched Qty','Dispatched Amount']+(['Other Sizes'] if 'Other Sizes' in report.columns else [])
    report=report.reindex(columns=display_cols)
    report['Dispatched Amount']=report['Dispatched Amount'].map(lambda v:f"₹{v:,.2f}")
    total_dispatched_qty=int(amount_by_group['Dispatched Qty'].sum())
    total_dispatched_amount=float(amount_by_group['Dispatched Amount'].sum()) if not amount_by_group.empty else 0.0
    metric_cols=st.columns(2)
    metric_cols[0].metric("Total SKU Qty",f"{total_dispatched_qty:,} Pcs")
    metric_cols[1].metric("Total Amount",f"₹{total_dispatched_amount:,.2f}")
    st.dataframe(report, use_container_width=True, hide_index=True)
    if shown.empty:
        st.info('પસંદ કરેલા filter માટે dispatched history મળી નથી.')
    if view=='party' and not shown.empty:
        pr=one("SELECT party_name,phone_number,address,city,state,gst_number,reference,transport_details,transport_gst_number FROM parties WHERE party_name=:name ORDER BY id LIMIT 1",{'name':chosen}) or {}
        info=[('Party Name',pr.get('party_name')),('Phone Number',pr.get('phone_number')),('Address',pr.get('address')),('City',pr.get('city')),('State',pr.get('state')),('Party GST Number',pr.get('gst_number')),('Reference',pr.get('reference')),('Transport Name',pr.get('transport_details')),('Transport ID',pr.get('transport_gst_number'))]
        pdf=professional_report_pdf_bytes(f"PARTY WISE DISPATCHED HISTORY - {chosen}",info,report,[('Total SKU Qty',f'{total_dispatched_qty} Pcs'),('Total Amount',f'₹{total_dispatched_amount:,.2f}')])
    else:
        pdf=professional_report_pdf_bytes(title,[('Selected Agent',chosen)],report,[('Total SKU Qty',f'{total_dispatched_qty} Pcs'),('Total Amount',f'₹{total_dispatched_amount:,.2f}')])
    st.download_button('Download PDF',pdf,file_name=filename,mime='application/pdf',key=f'{view}_dispatched_history_pdf',use_container_width=True)


def page_cancelled_orders():
    st.title('Cancelled Orders')
    cancelled=q("""SELECT p.party_name AS \"Party Name\",COALESCE(a.agent_name,'—') AS \"Agent Name\",o.order_no AS \"Order No.\",o.order_date AS \"Order Date\",i.particulars AS \"SKU Code\",s.size_code AS Size,s.ordered_qty AS \"Order Qty\",s.cancelled AS Cancelled FROM orders o JOIN parties p ON p.id=o.party_id LEFT JOIN agents a ON a.id=p.agent_id JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id WHERE o.cancelled=1 OR s.cancelled=1 OR EXISTS(SELECT 1 FROM order_size_cancellations c WHERE c.order_size_id=s.id) ORDER BY o.order_no DESC""")
    if cancelled.empty: st.info('Cancelled orders નથી.')
    else: st.dataframe(cancelled,use_container_width=True,hide_index=True,column_config={c:st.column_config.Column(c,alignment='center') for c in cancelled.columns})
    st.download_button('Download Cancelled PDF',pending_report_pdf_bytes('Cancelled Orders',cancelled),file_name='shubhvastra_cancelled_orders.pdf',mime='application/pdf',key='utilities_cancelled_pdf')

def party_order_summary_pdf(df, totals):
    buff=io.BytesIO(); doc=SimpleDocTemplate(buff,pagesize=landscape(A4),rightMargin=8*mm,leftMargin=8*mm,topMargin=10*mm,bottomMargin=10*mm)
    styles=getSampleStyleSheet(); story=[Paragraph("SHUBHVASTRA — PARTY ORDER SUMMARY",styles["Title"]),Spacer(1,4*mm)]
    cols=["Party Name","City","Phone Number","Total Qty","Total Amount","Pending Qty","Pending Amount","Dispatched Qty","Dispatched Amount"]
    data=[cols]
    for _,r in df.iterrows():
        data.append([str(r.get("Party Name","")),str(r.get("City","")),str(r.get("Phone Number","")),str(int(r.get("Total Qty",0))),f"₹{float(r.get('Total Amount',0)):,.2f}",str(int(r.get("Pending Qty",0))),f"₹{float(r.get('Pending Amount',0)):,.2f}",str(int(r.get("Dispatched Qty",0))),f"₹{float(r.get('Dispatched Amount',0)):,.2f}"])
    data.append(["TOTAL","","",str(int(totals.get("Total Qty",0))),f"₹{float(totals.get('Total Amount',0)):,.2f}",str(int(totals.get("Pending Qty",0))),f"₹{float(totals.get('Pending Amount',0)):,.2f}",str(int(totals.get("Dispatched Qty",0))),f"₹{float(totals.get('Dispatched Amount',0)):,.2f}"])
    tab=Table(data,repeatRows=1,colWidths=[42*mm,22*mm,27*mm,18*mm,27*mm,18*mm,27*mm,22*mm,29*mm])
    tab.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#173b5c")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("GRID",(0,0),(-1,-1),0.4,colors.grey),("FONTSIZE",(0,0),(-1,-1),7),("ALIGN",(3,1),(-1,-1),"CENTER"),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("BACKGROUND",(0,-1),(-1,-1),colors.HexColor("#eaf3fb")),("FONTNAME",(0,-1),(-1,-1),"Helvetica-Bold")]))
    story.append(tab); doc.build(story); return buff.getvalue()


def _party_order_detail_rows(party_id):
    """Return one row per Order/SKU with M, L, XL and XXL quantities as columns."""
    rows=q("""SELECT o.id AS order_id,o.order_no AS "Order No",o.order_date AS "Order Date",
        i.particulars AS "SKU Code",s.size_code AS Size,s.ordered_qty AS "Ordered Qty",
        COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0) AS "Dispatched Qty",
        COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0) AS "Cancelled Qty",
        i.piece_rate AS Rate,COALESCE(i.discount,0) AS "Discount %"
        FROM orders o JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id
        WHERE o.party_id=:pid AND o.cancelled=0 ORDER BY o.order_date DESC,o.order_no DESC,i.sr_no,s.size_code""",{"pid":int(party_id)})
    output_columns=["Order No","Order Date","SKU Code","M","L","XL","XXL",
                    "Ordered Qty","Dispatched Qty","Pending Qty","Rate","Discount %",
                    "Order Amount","Dispatched Amount","Pending Amount"]
    if rows.empty:
        return pd.DataFrame(columns=output_columns)

    # Normalize numeric fields before aggregation.
    for col in ("Ordered Qty","Dispatched Qty","Cancelled Qty","Rate","Discount %"):
        rows[col]=pd.to_numeric(rows[col],errors="coerce").fillna(0)
    rows["Size"]=rows["Size"].astype(str).str.upper().str.strip()
    rows["Pending Qty"]=(rows["Ordered Qty"]-rows["Dispatched Qty"]-rows["Cancelled Qty"]).clip(lower=0)
    group=["Order No","Order Date","SKU Code","Rate","Discount %"]

    # Pivot only ordered quantity into size columns. This avoids the previous
    # MultiIndex pivot labels ("Ordered Qty M") that caused KeyError for M/L/XL/XXL.
    size_pivot=(rows.groupby(group+["Size"],dropna=False)["Ordered Qty"]
                    .sum().unstack("Size",fill_value=0).reset_index())
    for size in ("M","L","XL","XXL"):
        if size not in size_pivot.columns:
            size_pivot[size]=0

    totals=(rows.groupby(group,dropna=False,as_index=False)
                .agg({"Ordered Qty":"sum","Dispatched Qty":"sum","Pending Qty":"sum"}))
    result=size_pivot.merge(totals,on=group,how="left")
    for size in ("M","L","XL","XXL"):
        result[size]=pd.to_numeric(result[size],errors="coerce").fillna(0).astype(int)
    for col in ("Ordered Qty","Dispatched Qty","Pending Qty"):
        result[col]=pd.to_numeric(result[col],errors="coerce").fillna(0).astype(int)
    net=1-pd.to_numeric(result["Discount %"],errors="coerce").fillna(0)/100
    result["Order Amount"]=result["Ordered Qty"]*result["Rate"]*net
    result["Dispatched Amount"]=result["Dispatched Qty"]*result["Rate"]*net
    result["Pending Amount"]=result["Pending Qty"]*result["Rate"]*net
    return result.reindex(columns=output_columns)



def party_order_combined_pdf(party_name, total_df, pending_df, dispatched_df):
    """One PDF containing three separately titled order tables."""
    buff=io.BytesIO()
    doc=SimpleDocTemplate(buff,pagesize=landscape(A4),rightMargin=8*mm,leftMargin=8*mm,topMargin=8*mm,bottomMargin=8*mm)
    styles=getSampleStyleSheet()
    story=[Paragraph(f"{party_name} — TOTAL ORDER REPORT",styles["Title"]),Spacer(1,3*mm)]
    def add_section(title, frame):
        story.append(Paragraph(title,styles["Heading2"]))
        cols=[c for c in ["Order No","Order Date","SKU Code","M","L","XL","XXL","Ordered Qty","Dispatched Qty","Pending Qty","Order Amount","Dispatched Amount","Pending Amount"] if c in frame.columns]
        data=[cols]
        for _,row in frame.iterrows():
            data.append([str(row.get(c,"")) for c in cols])
        if len(data)==1:
            data.append(["No records"]+[""]*(len(cols)-1))
        widths=[17*mm,20*mm,42*mm,10*mm,10*mm,10*mm,10*mm,17*mm,19*mm,16*mm,23*mm,25*mm,23*mm]
        widths=widths[:len(cols)]
        t=Table(data,repeatRows=1,colWidths=widths,hAlign="LEFT")
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#173b5c")),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
            ("FONTSIZE",(0,0),(-1,-1),6.5),("GRID",(0,0),(-1,-1),.35,colors.grey),
            ("ALIGN",(0,0),(-1,-1),"CENTER"),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ("LEFTPADDING",(0,0),(-1,-1),2),("RIGHTPADDING",(0,0),(-1,-1),2),
            ("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3)]))
        story.extend([t,Spacer(1,3*mm)])
    add_section("Total Order List",total_df)
    add_section("Total Pending Order List",pending_df)
    add_section("Total Dispatched Order List",dispatched_df)
    doc.build(story)
    return buff.getvalue()

def page_reports():
    st.title("Order Reports")
    st.subheader("Party Wise Order Report")
    st.caption("જે Party ના Order Form આવ્યા છે તે જ Party અહીં દેખાશે. Party પસંદ કરો; તેની Total, Pending અને Dispatched Order Sheets બાજુબાજુમાં મળશે.")
    search=st.text_input("Search Party Name / City / Phone",key="party_order_report_search",placeholder="Party name, city અથવા phone લખો...")
    parties=q("""SELECT p.id,p.party_name AS "Party Name",p.city AS City,p.phone_number AS "Phone Number",
        COALESCE(SUM(s.ordered_qty),0) AS "Total Qty",
        COALESCE(SUM(s.ordered_qty*i.piece_rate*(1-COALESCE(i.discount,0)/100.0)),0) AS "Total Amount",
        COALESCE(SUM(s.ordered_qty-COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)-COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0)),0) AS "Pending Qty",
        COALESCE(SUM((s.ordered_qty-COALESCE((SELECT SUM(d.qty) FROM order_dispatches d WHERE d.order_size_id=s.id),0)-COALESCE((SELECT SUM(c.qty) FROM order_size_cancellations c WHERE c.order_size_id=s.id),0))*i.piece_rate*(1-COALESCE(i.discount,0)/100.0)),0) AS "Pending Amount",
        COALESCE(SUM((SELECT COALESCE(SUM(d.qty),0) FROM order_dispatches d WHERE d.order_size_id=s.id)),0) AS "Dispatched Qty",
        COALESCE(SUM((SELECT COALESCE(SUM(d.qty),0) FROM order_dispatches d WHERE d.order_size_id=s.id)*i.piece_rate*(1-COALESCE(i.discount,0)/100.0)),0) AS "Dispatched Amount"
        FROM parties p JOIN orders o ON o.party_id=p.id JOIN order_items i ON i.order_id=o.id JOIN order_item_sizes s ON s.order_item_id=i.id
        WHERE o.cancelled=0 GROUP BY p.id,p.party_name,p.city,p.phone_number ORDER BY LOWER(p.party_name)""")
    if search.strip() and not parties.empty:
        mask=parties[["Party Name","City","Phone Number"]].fillna("").astype(str).apply(lambda c:c.str.contains(search.strip(),case=False,regex=False)).any(axis=1)
        parties=parties[mask].reset_index(drop=True)
    if parties.empty:
        st.info("Search મુજબ કોઈ Party Order મળી નથી." if search.strip() else "હજુ કોઈ Party ના Order નથી.")
        return
    party_view=parties.drop(columns=["id"])
    center_cols={c:st.column_config.NumberColumn(c,format="%d",alignment="center") for c in ["Total Qty","Pending Qty","Dispatched Qty"]}
    center_cols.update({c:st.column_config.NumberColumn(c,format="₹%.2f",alignment="center") for c in ["Total Amount","Pending Amount","Dispatched Amount"]})
    event=st.dataframe(party_view,use_container_width=True,hide_index=True,column_config=center_cols,on_select="rerun",selection_mode="single-row",key="party_order_report_table")
    selected=None
    try:
        if event.selection.rows: selected=parties.iloc[int(event.selection.rows[0])]
    except Exception: pass
    if selected is None:
        chosen=st.selectbox("Select Party to open its Order Sheets",parties.id.tolist(),format_func=lambda pid: parties.loc[parties.id==pid,"Party Name"].iloc[0]+" — "+str(parties.loc[parties.id==pid,"City"].iloc[0]),key="party_order_report_select")
        selected=parties.loc[parties.id==chosen].iloc[0]
    pid=int(selected["id"]); party_name=str(selected["Party Name"])
    st.markdown(f"### {party_name} — Order Details")
    details=_party_order_detail_rows(pid)
    if details.empty: st.info("આ Party માટે Order Details ઉપલબ્ધ નથી."); return
    pending=details[pd.to_numeric(details["Pending Qty"],errors="coerce").fillna(0)>0].copy()
    dispatched=details[pd.to_numeric(details["Dispatched Qty"],errors="coerce").fillna(0)>0].copy()
    combined_pdf=party_order_combined_pdf(party_name,details,pending,dispatched)
    safe_party="".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in party_name).strip("_") or "Party"
    st.download_button("Total Report",combined_pdf,file_name=f"{safe_party}_Total_Report.pdf",
                       mime="application/pdf",key=f"party_{pid}_combined_total_report",type="primary")
    tabs=st.tabs(["Total Order List","Total Pending Order List","Total Dispatched Order List"])
    for tab,df,title,slug,qtycol,amtcol in [
        (tabs[0],details,"Total Order List","total_orders","Ordered Qty","Order Amount"),
        (tabs[1],pending,"Total Pending Order List","pending_orders","Pending Qty","Pending Amount"),
        (tabs[2],dispatched,"Total Dispatched Order List","dispatched_orders","Dispatched Qty","Dispatched Amount")]:
        with tab:
            qty=int(pd.to_numeric(df[qtycol],errors="coerce").fillna(0).sum()) if not df.empty else 0
            amount=float(pd.to_numeric(df[amtcol],errors="coerce").fillna(0).sum()) if not df.empty else 0.0
            m1,m2=st.columns(2); m1.metric("Pieces",f"{qty:,}"); m2.metric("Amount",f"₹{amount:,.2f}")
            st.dataframe(df.drop(columns=["Rate","Discount %"],errors="ignore"),use_container_width=True,hide_index=True)
            safe="".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in party_name).strip("_") or "Party"
            st.download_button(f"Download {title} PDF",pending_report_pdf_bytes(f"{party_name} — {title}",df),file_name=f"{safe}_{slug}.pdf",mime="application/pdf",key=f"party_{pid}_{slug}_pdf")
            df_download(df,f"{safe}_{slug}.csv",f"Export {title} CSV")



def page_users():
    """Admin-only user access management. Passwords are stored as secure hashes."""
    st.subheader("User Access Management")
    st.caption("Username, Role, Agent Name અને Password અહીંથી manage કરો. સુરક્ષા માટે હાલનો password વાંચી શકાતો નથી; Admin નવો password reset કરી શકે છે.")
    agents = q("SELECT id, agent_name FROM agents ORDER BY LOWER(agent_name)")
    agent_labels = {int(r["id"]): str(r["agent_name"]) for _, r in agents.iterrows()} if not agents.empty else {}

    users = q("""SELECT u.id,u.username,u.role,u.active,u.agent_id,a.agent_name
                 FROM users u LEFT JOIN agents a ON a.id=u.agent_id
                 ORDER BY LOWER(u.username)""")
    if not users.empty:
        display = users[["username","role","active","agent_name"]].copy()
        display.columns = ["User Name","Role","Active","Agent Name"]
        display["Active"] = display["Active"].map({1:"Yes",0:"No"})
        display["Password"] = "Protected (hashed)"
        st.dataframe(display, use_container_width=True, hide_index=True)
    else:
        st.info("હજુ કોઈ user account નથી.")

    st.markdown("#### Add New User")
    new_role = st.selectbox("Role", ["admin","member","staff","agent"], format_func=lambda x:x.title(), key="admin_new_role")
    agent_options = [None] + list(agent_labels.keys())
    new_agent = None
    if new_role == "agent":
        new_agent = st.selectbox("Agent Name *", agent_options,
            format_func=lambda x:"— Select Agent —" if x is None else agent_labels.get(x,str(x)), key="admin_new_agent")
    with st.form("admin_add_user_form", clear_on_submit=True):
        c1,c2 = st.columns(2)
        new_username = c1.text_input("User Name", key="admin_new_username")
        c2.write(f"Role: **{new_role.title()}**")
        c3,c4 = st.columns(2)
        new_password = c3.text_input("Password", type="password", key="admin_new_password")
        new_confirm = c4.text_input("Confirm Password", type="password", key="admin_new_confirm")
        add_user = st.form_submit_button("Add User", type="primary")
    if add_user:
        uname = new_username.strip()
        if not uname:
            st.error("User Name જરૂરી છે.")
        elif len(new_password) < 10:
            st.error("Password ઓછામાં ઓછો 10 characters નો રાખો.")
        elif new_password != new_confirm:
            st.error("બંને Password સરખા નથી.")
        elif one("SELECT id FROM users WHERE LOWER(username)=LOWER(:u)", {"u":uname}):
            st.error("આ User Name પહેલેથી ઉપયોગમાં છે.")
        elif new_role == "agent" and new_agent is None:
            st.error("Agent Role માટે Agent Master માંથી Agent પસંદ કરો.")
        else:
            run("INSERT INTO users(username,password_hash,role,active,agent_id) VALUES(:u,:p,:r,1,:a)",
                {"u":uname,"p":generate_password_hash(new_password),"r":new_role,"a":new_agent if new_role=="agent" else None})
            st.success(f"User '{uname}' સફળતાપૂર્વક બનાવ્યો.")
            st.rerun()

    st.divider()
    st.markdown("#### Edit User / Reset Password")
    users = q("SELECT id,username,role,active,agent_id FROM users ORDER BY LOWER(username)")
    if users.empty:
        return
    user_ids = [int(x) for x in users["id"].tolist()]
    selected_id = st.selectbox("Select User", user_ids,
        format_func=lambda uid: str(users.loc[users.id==uid,"username"].iloc[0]), key="admin_edit_user_id")
    selected = users.loc[users.id==selected_id].iloc[0]
    current_role = str(selected["role"])
    edit_role = st.selectbox("Role", ["admin","member","staff","agent"], index=( ["admin","member","staff","agent"].index(current_role) if current_role in ["admin","member","staff","agent"] else 2), format_func=lambda x:x.title(), key=f"admin_edit_role_{selected_id}")
    old_agent = int(selected["agent_id"]) if pd.notna(selected["agent_id"]) else None
    agent_values = [None] + list(agent_labels.keys())
    edit_agent = None
    if edit_role == "agent":
        edit_agent = st.selectbox("Agent Name *", agent_values,
            index=agent_values.index(old_agent) if old_agent in agent_values else 0,
            format_func=lambda x:"— Select Agent —" if x is None else agent_labels.get(x,str(x)), key=f"admin_edit_agent_{selected_id}")
    with st.form(f"admin_edit_user_form_{selected_id}"):
        c1,c2 = st.columns(2)
        edit_username = c1.text_input("User Name", value=str(selected["username"]))
        c2.write(f"Role: **{edit_role.title()}**")
        active = st.checkbox("User Active", value=bool(int(selected["active"])))
        st.caption("Password બદલવો હોય તો નીચે બંને fields ભરો; ખાલી રાખશો તો હાલનો Password યથાવત્ રહેશે.")
        c3,c4 = st.columns(2)
        reset_password = c3.text_input("New Password", type="password")
        reset_confirm = c4.text_input("Confirm New Password", type="password")
        save_user = st.form_submit_button("Save User Changes", type="primary")
    if save_user:
        uname = edit_username.strip()
        duplicate = one("SELECT id FROM users WHERE LOWER(username)=LOWER(:u) AND id<>:id", {"u":uname,"id":selected_id}) if uname else None
        if not uname:
            st.error("User Name ખાલી ન રાખો.")
        elif duplicate:
            st.error("આ User Name બીજા user માટે ઉપયોગમાં છે.")
        elif edit_role == "agent" and edit_agent is None:
            st.error("Agent Role માટે Agent Master માંથી Agent પસંદ કરો.")
        elif bool(active) is False and selected_id == int(current_user()["id"]):
            st.error("તમે હાલના logged-in Admin ને disable કરી શકતા નથી.")
        elif reset_password and len(reset_password) < 10:
            st.error("New Password ઓછામાં ઓછો 10 characters નો રાખો.")
        elif reset_password != reset_confirm:
            st.error("New Password અને Confirm Password સરખા નથી.")
        else:
            params={"u":uname,"r":edit_role,"a":edit_agent if edit_role=="agent" else None,"active":1 if active else 0,"id":selected_id}
            run("UPDATE users SET username=:u,role=:r,agent_id=:a,active=:active WHERE id=:id",params)
            if reset_password:
                run("UPDATE users SET password_hash=:p WHERE id=:id",{"p":generate_password_hash(reset_password),"id":selected_id})
            st.success(f"User '{uname}' ની વિગતો અપડેટ થઈ.")
            st.rerun()

    # Delete is available only for non-admin accounts. Admin accounts are protected.
    st.divider()
    st.markdown("#### Delete User")
    if str(selected["role"]).lower() == "admin":
        st.info("Admin User Delete કરી શકાતો નથી. Admin account સુરક્ષા માટે protected છે.")
    else:
        st.warning(f"શું તમે User '{selected['username']}' ને કાયમી Delete કરવા માંગો છો?")
        delete_col, cancel_col = st.columns(2)
        if delete_col.button("Delete User", type="primary", key=f"request_delete_user_{selected_id}"):
            st.session_state["confirm_delete_user_id"] = int(selected_id)
        pending_delete_user = st.session_state.get("confirm_delete_user_id")
        if pending_delete_user == int(selected_id):
            st.error("આ User account અને તેની login access કાયમી દૂર થશે.")
            yes_col, no_col = st.columns(2)
            if yes_col.button("YES — Delete User", type="primary", key=f"confirm_delete_user_{selected_id}"):
                try:
                    if int(selected_id) == int(current_user()["id"]):
                        raise ValueError("હાલમાં Login થયેલા Admin accountને delete કરી શકાતો નથી.")
                    target = one("SELECT id,role,username FROM users WHERE id=:id", {"id": int(selected_id)})
                    if not target:
                        raise ValueError("User પહેલેથી delete થયો છે.")
                    if str(target.get("role","")).lower() == "admin":
                        raise ValueError("Admin account delete કરવાની મંજૂરી નથી.")
                    active_admins = int(one("SELECT COUNT(*) AS n FROM users WHERE role='admin' AND active=1")["n"])
                    if active_admins < 1:
                        raise ValueError("ઓછામાં ઓછો એક Active Admin જરૂરી છે.")
                    run("DELETE FROM users WHERE id=:id", {"id": int(selected_id)})
                    st.session_state.pop("confirm_delete_user_id", None)
                    st.success(f"User '{target['username']}' Delete થયો.")
                    st.rerun()
                except Exception as user_delete_error:
                    st.error(f"User Delete થઈ શક્યો નથી: {user_delete_error}")
            if no_col.button("NO — Cancel", key=f"cancel_delete_user_{selected_id}"):
                st.session_state.pop("confirm_delete_user_id", None)
                st.rerun()


# ------------------------------------------------------------------
# FULL BACKUP EXPORT HELPERS
# ------------------------------------------------------------------
def _backup_table_names():
    """Return all application tables, including user access and transaction history."""
    inspector = inspect(engine)
    preferred = ["agents", "parties", "sku_master", "orders", "order_items",
                 "order_item_sizes", "order_dispatches", "order_size_cancellations", "users"]
    existing = set(inspector.get_table_names())
    return [name for name in preferred if name in existing] + sorted(existing - set(preferred))


def _backup_json_default(value):
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if hasattr(value, "item"):
        return value.item()
    return str(value)


def _full_backup_payload():
    tables = {}
    for table_name in _backup_table_names():
        frame = q(f'SELECT * FROM "{table_name}"')
        tables[table_name] = frame.where(pd.notna(frame), None).to_dict(orient="records")
    return {
        "format": "shubhvastra-full-backup",
        "format_version": 1,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "database_engine": engine.dialect.name,
        "tables": tables,
    }


def make_sqlite_database_backup():
    """Build a portable .db snapshot of every current application table."""
    import sqlite3
    buff = io.BytesIO()
    # SQLite requires a real file; create it temporarily and return its bytes.
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".db") as tmp:
        target = sqlite3.connect(tmp.name)
        try:
            for table_name in _backup_table_names():
                frame = q(f'SELECT * FROM "{table_name}"')
                # Convert timestamps/dates and nullable values to SQLite-friendly values.
                for col in frame.columns:
                    if pd.api.types.is_datetime64_any_dtype(frame[col]):
                        frame[col] = frame[col].map(lambda x: x.isoformat() if pd.notna(x) else None)
                frame.to_sql(table_name, target, if_exists="replace", index=False)
            target.commit()
        finally:
            target.close()
        tmp.seek(0)
        buff.write(tmp.read())
    return buff.getvalue()



# ------------------------------------------------------------------
# AUTOMATIC HOURLY SERVER BACKUP (.db)
# ------------------------------------------------------------------
_BACKUP_THREAD_STARTED = False
_BACKUP_THREAD_LOCK = threading.Lock()
_BACKUP_INTERVAL_SECONDS = 60 * 60
_BACKUP_RETENTION_DAYS = 30


def server_backup_directory():
    """Choose an explicit BACKUP_DIR, otherwise Render persistent disk, else app folder."""
    configured = os.getenv("BACKUP_DIR", "").strip()
    if configured:
        return Path(configured).expanduser().resolve()
    render_disk = Path("/var/data")
    if render_disk.exists() and render_disk.is_dir():
        return (render_disk / "shubhvastra_backups").resolve()
    return (BASE / "backups").resolve()


def _backup_manifest_path(directory):
    return directory / "backup_manifest.json"


def _read_backup_manifest(directory):
    path = _backup_manifest_path(directory)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def create_hourly_server_backup():
    """Write a portable .db snapshot to the configured server backup folder."""
    directory = server_backup_directory()
    directory.mkdir(parents=True, exist_ok=True)
    snapshot = make_sqlite_database_backup()
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    filename = f"shubhvastra_auto_backup_{now.strftime('%Y%m%d_%H%M%S')}.db"
    destination = directory / filename
    temp_destination = directory / (filename + ".tmp")
    temp_destination.write_bytes(snapshot)
    temp_destination.replace(destination)

    manifest = _read_backup_manifest(directory)
    history = manifest.get("history", [])
    if not isinstance(history, list):
        history = []
    history.insert(0, {
        "filename": filename,
        "path": str(destination),
        "created_at": now.isoformat(timespec="seconds"),
        "size_bytes": len(snapshot),
        "database_engine": engine.dialect.name,
    })
    # Keep metadata compact and retain at least the most recent 30 days.
    cutoff = now.timestamp() - (_BACKUP_RETENTION_DAYS * 86400)
    retained = []
    for item in history:
        try:
            stamp = datetime.fromisoformat(item.get("created_at", "")).timestamp()
        except Exception:
            stamp = now.timestamp()
        if stamp >= cutoff or len(retained) < 2:
            retained.append(item)
    manifest_data = {
        "last_backup_at": now.isoformat(timespec="seconds"),
        "last_backup_path": str(destination),
        "backup_interval_seconds": _BACKUP_INTERVAL_SECONDS,
        "history": retained[:1000],
    }
    _backup_manifest_path(directory).write_text(
        json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # Remove expired .db snapshots only; never touch unrelated files.
    for old in directory.glob("shubhvastra_auto_backup_*.db"):
        if old == destination:
            continue
        try:
            if old.stat().st_mtime < cutoff:
                old.unlink()
        except OSError:
            pass
    return manifest_data


def _hourly_backup_worker():
    """Background worker: create a backup immediately, then every hour."""
    while True:
        try:
            directory = server_backup_directory()
            manifest = _read_backup_manifest(directory) if directory.exists() else {}
            last = manifest.get("last_backup_at")
            due = True
            if last:
                try:
                    last_dt = datetime.fromisoformat(last)
                    if last_dt.tzinfo is None:
                        last_dt = last_dt.replace(tzinfo=ZoneInfo("Asia/Kolkata"))
                    due = (datetime.now(ZoneInfo("Asia/Kolkata")) - last_dt).total_seconds() >= _BACKUP_INTERVAL_SECONDS
                except Exception:
                    due = True
            if due:
                create_hourly_server_backup()
        except Exception as exc:
            # Persist a readable error record where possible; app continues running.
            try:
                directory = server_backup_directory()
                directory.mkdir(parents=True, exist_ok=True)
                error_info = {
                    "last_error_at": datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(timespec="seconds"),
                    "last_error": str(exc),
                }
                (directory / "backup_error.json").write_text(
                    json.dumps(error_info, ensure_ascii=False, indent=2), encoding="utf-8"
                )
            except Exception:
                pass
        time.sleep(60)


def start_hourly_server_backup():
    """Start one daemon worker per app process."""
    global _BACKUP_THREAD_STARTED
    with _BACKUP_THREAD_LOCK:
        if _BACKUP_THREAD_STARTED:
            return
        worker = threading.Thread(
            target=_hourly_backup_worker,
            name="shubhvastra-hourly-backup",
            daemon=True,
        )
        worker.start()
        _BACKUP_THREAD_STARTED = True


def get_server_backup_status():
    directory = server_backup_directory()
    manifest = _read_backup_manifest(directory) if directory.exists() else {}
    latest = manifest.get("history", [])
    latest_item = latest[0] if isinstance(latest, list) and latest else None
    error = None
    error_path = directory / "backup_error.json"
    if error_path.exists():
        try:
            error = json.loads(error_path.read_text(encoding="utf-8"))
        except Exception:
            error = {"last_error": "Backup error log વાંચી શકાયો નથી."}
    return directory, latest_item, error


# Start automatic backup service once when this app process starts.
start_hourly_server_backup()

def make_party_master_csv():
    """Export the latest Party Master rows with their linked Agent names."""
    frame = q("""SELECT p.id AS Party_ID, p.party_name AS Party_Name,
        p.phone_number AS Phone_Number, p.address AS Address, p.city AS City,
        p.state AS State, p.gst_number AS Party_GST_Number, p.reference AS Reference,
        p.transport_details AS Transport_Name, p.transport_gst_number AS Transport_ID,
        a.agent_name AS Agent_Name
        FROM parties p LEFT JOIN agents a ON a.id=p.agent_id
        ORDER BY LOWER(p.party_name), LOWER(p.city), p.id""")
    return frame.to_csv(index=False).encode("utf-8-sig")


def make_full_backup():
    """Create ZIP containing full JSON, portable database snapshot and Party CSV."""
    import zipfile
    payload = _full_backup_payload()
    json_bytes = json.dumps(payload, ensure_ascii=False, indent=2, default=_backup_json_default).encode("utf-8")
    db_bytes = make_sqlite_database_backup()
    parties_csv = make_party_master_csv()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("1_full_restore.json", json_bytes)
        archive.writestr("2_shubhvastra_database.db", db_bytes)
        archive.writestr("3_export_parties.csv", parties_csv)
    return out.getvalue()


# ------------------------------------------------------------------
# SAFE DATABASE RESTORE (SQLite backup -> SQLite or PostgreSQL)
# ------------------------------------------------------------------
def restore_full_backup(uploaded_bytes, uploaded_name):
    """Safely merge a SQLite backup into the live database.

    Parent IDs are remapped when a live row already occupies the source ID.
    Foreign-key values must resolve through verified parent mappings before
    child rows are inserted. Source SQLite FK integrity is checked first.
    Existing live rows are never deleted or overwritten.
    """
    import sqlite3
    import tempfile
    import zipfile
    from datetime import date as _date, datetime as _datetime

    raw = bytes(uploaded_bytes)
    db_bytes = raw
    lower_name = str(uploaded_name or "").lower()
    if lower_name.endswith(".zip") or raw[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
                candidates = [n for n in archive.namelist()
                              if n.lower().endswith((".db", ".sqlite", ".sqlite3"))]
                if not candidates:
                    raise ValueError("ZIP માં restore કરવા માટે .db/.sqlite file મળી નથી.")
                candidates.sort(key=lambda n: ("shubhvastra_database" not in n.lower(),
                                               "database" not in n.lower(), n))
                db_bytes = archive.read(candidates[0])
        except zipfile.BadZipFile as exc:
            raise ValueError("Uploaded ZIP file ખોટી અથવા અધૂરી છે.") from exc
    elif not lower_name.endswith((".db", ".sqlite", ".sqlite3")):
        raise ValueError("માત્ર Shubhvastra .db અથવા Full Backup .zip file upload કરો.")

    if not db_bytes:
        raise ValueError("Uploaded database file ખાલી છે.")

    with tempfile.NamedTemporaryFile(suffix=".db") as tmp:
        tmp.write(db_bytes)
        tmp.flush()
        source = sqlite3.connect(f"file:{tmp.name}?mode=ro", uri=True)
        source.row_factory = sqlite3.Row
        try:
            integrity = source.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise ValueError(f"Database integrity check નિષ્ફળ: {integrity}")
            # Validate the uploaded SQLite source before touching the live DB.
            fk_issues = source.execute("PRAGMA foreign_key_check").fetchmany(20)
            if fk_issues:
                details = "; ".join(
                    f"table={r[0]}, rowid={r[1]}, parent={r[2]}, fk_index={r[3]}"
                    for r in fk_issues
                )
                raise ValueError(
                    "Uploaded SQLite backup માં જ orphan Foreign Key records છે. "
                    "Live PostgreSQL માં restore શરૂ કરાયો નથી. વિગતો: " + details
                )
            source_tables = {r[0] for r in source.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            required = {"agents", "parties", "sku_master", "orders", "order_items",
                        "order_item_sizes", "order_dispatches", "order_size_cancellations", "users"}
            missing = required - source_tables
            if missing:
                raise ValueError("Backup માં જરૂરી tables ગાયબ છે: " + ", ".join(sorted(missing)))

            preferred_order = ["agents", "parties", "sku_master", "orders", "order_items",
                               "order_item_sizes", "order_dispatches", "order_size_cancellations", "users"]
            table_order = preferred_order + sorted(source_tables - set(preferred_order))
            payload, source_columns = {}, {}
            for table in table_order:
                cols = [r[1] for r in source.execute(f'PRAGMA table_info("{table}")')]
                source_columns[table] = cols
                payload[table] = [dict(row) for row in source.execute(f'SELECT * FROM "{table}"')]
        finally:
            source.close()

    inspector = inspect(engine)
    live_tables = set(inspector.get_table_names())
    missing_live = set(table_order) - live_tables
    if missing_live:
        raise RuntimeError("Live database schema માં backup ની આ tables નથી: " + ", ".join(sorted(missing_live)))

    live_columns, primary_keys, foreign_keys, unique_keys = {}, {}, {}, {}
    for table in table_order:
        cols = inspector.get_columns(table)
        live_columns[table] = {c["name"]: str(c["type"]).upper() for c in cols}
        unknown = set(source_columns[table]) - set(live_columns[table])
        if unknown:
            raise ValueError(f"{table} table માં backup ના અજાણ્યા columns છે: {', '.join(sorted(unknown))}")
        missing_required = [c["name"] for c in cols
                            if c.get("nullable") is False and c.get("default") is None
                            and c["name"] not in source_columns[table] and c["name"] != "id"]
        if missing_required:
            raise ValueError(f"{table} table માટે backup માં જરૂરી columns નથી: {', '.join(missing_required)}")
        pk = inspector.get_pk_constraint(table).get("constrained_columns") or []
        primary_keys[table] = pk
        fks = []
        for fk in inspector.get_foreign_keys(table):
            if fk.get("constrained_columns") and fk.get("referred_table") and fk.get("referred_columns"):
                fks.append((fk["constrained_columns"], fk["referred_table"], fk["referred_columns"]))
        foreign_keys[table] = fks
        uks = []
        for item in inspector.get_unique_constraints(table):
            key = item.get("column_names") or []
            if key:
                uks.append(key)
        for item in inspector.get_indexes(table):
            key = item.get("column_names") or []
            if item.get("unique") and key:
                uks.append(key)
        unique_keys[table] = uks

    def convert_value(value, type_name):
        if value is None:
            return None
        t = type_name.upper()
        if "TIMESTAMP" in t or "DATETIME" in t:
            if isinstance(value, _datetime):
                return value
            return _datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if t == "DATE" or t.startswith("DATE("):
            if isinstance(value, _date) and not isinstance(value, _datetime):
                return value
            return _date.fromisoformat(str(value)[:10])
        return value

    def find_matching_row(conn, table, row, keys):
        """Find a row by a primary/unique key, using NULL-safe comparisons."""
        if not keys or any(k not in row for k in keys):
            return None
        clauses, params = [], {}
        for i, key in enumerate(keys):
            clauses.append(f'("{key}" = :k{i} OR ("{key}" IS NULL AND :k{i} IS NULL))')
            params[f"k{i}"] = row[key]
        return conn.execute(text(
            f'SELECT * FROM "{table}" WHERE ' + " AND ".join(clauses) + " LIMIT 1"), params
        ).mappings().first()

    counts = {}
    recovered_count = 0
    id_maps = {table: {} for table in table_order}
    # Keep source rows that cannot be attached to a verified parent in a separate
    # recovery table. This preserves the original row data without inventing links.
    recovery_table = SQLAlchemyTable(
        "restore_recovery_records", MetaData(),
        Column("id", Integer, primary_key=True, autoincrement=True),
        Column("source_backup", Text, nullable=False),
        Column("source_table", Text, nullable=False),
        Column("source_record_id", Text),
        Column("reason", Text, nullable=False),
        Column("record_json", Text, nullable=False),
    )
    recovery_table.create(bind=engine, checkfirst=True)
    with engine.begin() as conn:
        for table in table_order:
            cols = source_columns[table]
            inserted = 0
            pk_cols = primary_keys[table]
            id_col = "id" if "id" in cols and "id" in live_columns[table] else None

            for source_row in payload[table]:
                row = {col: convert_value(source_row.get(col), live_columns[table][col]) for col in cols}

                # Rewrite each foreign key only through a verified parent mapping.
                # If the source backup itself has orphaned rows, quarantine the full
                # row rather than guessing a parent, deleting it, or aborting all valid data.
                missing_parent = None
                for child_cols, parent_table, parent_cols in foreign_keys[table]:
                    for child_col, parent_col in zip(child_cols, parent_cols):
                        old_parent_id = row.get(child_col)
                        if old_parent_id is not None and parent_col == "id":
                            mapped_parent_id = id_maps.get(parent_table, {}).get(old_parent_id)
                            if mapped_parent_id is None:
                                missing_parent = (child_col, old_parent_id, parent_table)
                                break
                            row[child_col] = mapped_parent_id
                    if missing_parent:
                        break

                source_id = source_row.get(id_col) if id_col else None
                if missing_parent:
                    child_col, old_parent_id, parent_table = missing_parent
                    conn.execute(recovery_table.insert().values(
                        source_backup=str(uploaded_name or "uploaded backup"),
                        source_table=table,
                        source_record_id=None if source_id is None else str(source_id),
                        reason=(f"Missing parent mapping: {parent_table}.{old_parent_id} "
                                f"referenced by {table}.{child_col}"),
                        record_json=json.dumps(source_row, ensure_ascii=False, default=str),
                    ))
                    recovered_count += 1
                    if id_col and source_id is not None:
                        id_maps[table][source_id] = None
                    continue
                existing = None

                # Re-running the same backup is idempotent: first look for an
                # exact row (excluding its generated primary key).
                exact_keys = [c for c in cols if c != id_col]
                if exact_keys:
                    existing = find_matching_row(conn, table, row, exact_keys)

                # Otherwise try the original primary key, then declared unique keys.
                if existing is None and pk_cols:
                    existing = find_matching_row(conn, table, row, pk_cols)
                if existing is None:
                    for uk in unique_keys[table]:
                        existing = find_matching_row(conn, table, row, uk)
                        if existing is not None:
                            break

                if existing is not None:
                    if id_col and source_id is not None:
                        id_maps[table][source_id] = existing[id_col]
                    continue

                insert_row = dict(row)
                # Preserve source IDs when free. If occupied by a different
                # live record, let the destination generate a new ID.
                if id_col and source_id is not None:
                    occupied = conn.execute(
                        text(f'SELECT "{id_col}" FROM "{table}" WHERE "{id_col}"=:old_id'),
                        {"old_id": source_id}
                    ).first()
                    if occupied:
                        insert_row.pop(id_col, None)

                insert_cols = list(insert_row)
                names = ", ".join(f'"{c}"' for c in insert_cols)
                binds = ", ".join(f':v{i}' for i in range(len(insert_cols)))
                params = {f"v{i}": insert_row[c] for i, c in enumerate(insert_cols)}
                if id_col:
                    result = conn.execute(text(
                        f'INSERT INTO "{table}" ({names}) VALUES ({binds}) RETURNING "{id_col}"'), params)
                    actual_id = result.scalar_one()
                    if source_id is not None:
                        id_maps[table][source_id] = actual_id
                else:
                    conn.execute(text(f'INSERT INTO "{table}" ({names}) VALUES ({binds})'), params)
                inserted += 1

            counts[table] = inserted

        # Keep PostgreSQL identity sequences ahead of all restored IDs.
        if engine.dialect.name == "postgresql":
            for table in table_order:
                if "id" in live_columns[table]:
                    conn.execute(text(
                        f"SELECT setval(pg_get_serial_sequence(:table_name, 'id'), "
                        f"GREATEST(COALESCE((SELECT MAX(id) FROM \"{table}\"),1),1), "
                        f"EXISTS (SELECT 1 FROM \"{table}\"))"
                    ), {"table_name": table})

    counts["recovery_records_saved"] = recovered_count
    return counts



def restore_dispatch_status_only(uploaded_bytes, uploaded_name):
    """Replace ONLY dispatch/cancellation status from a SQLite backup.
    Matching is by order_no + sr_no + size_code, never by database IDs.
    Party, SKU, order details, users and all master data remain untouched.
    """
    import sqlite3, tempfile, zipfile
    raw = bytes(uploaded_bytes)
    db_bytes = raw
    name = str(uploaded_name or "").lower()
    if name.endswith(".zip") or raw[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
                candidates = [n for n in zf.namelist()
                              if n.lower().endswith((".db", ".sqlite", ".sqlite3"))]
                if not candidates:
                    raise ValueError("ZIP માં .db file મળી નથી.")
                candidates.sort(key=lambda n: ("shubhvastra_database" not in n.lower(),
                                                "database" not in n.lower(), n))
                db_bytes = zf.read(candidates[0])
        except zipfile.BadZipFile as exc:
            raise ValueError("Uploaded ZIP ખોટી અથવા અધૂરી છે.") from exc
    elif not name.endswith((".db", ".sqlite", ".sqlite3")):
        raise ValueError("માત્ર .db અથવા Full Backup .zip file upload કરો.")
    if not db_bytes:
        raise ValueError("Uploaded database ખાલી છે.")

    with tempfile.NamedTemporaryFile(suffix=".db") as tmp:
        tmp.write(db_bytes); tmp.flush()
        source = sqlite3.connect(f"file:{tmp.name}?mode=ro", uri=True)
        source.row_factory = sqlite3.Row
        try:
            integrity = source.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise ValueError(f"Backup integrity check નિષ્ફળ: {integrity}")
            tables = {r[0] for r in source.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            required = {"orders", "order_items", "order_item_sizes",
                        "order_dispatches", "order_size_cancellations"}
            if not required.issubset(tables):
                raise ValueError("Backup માં dispatch status માટે જરૂરી tables નથી.")

            def cols(table):
                return {r[1].lower(): r[1] for r in source.execute(f'PRAGMA table_info("{table}")')}
            oc, ic, sc, dc, cc = (cols(t) for t in
                ("orders", "order_items", "order_item_sizes", "order_dispatches", "order_size_cancellations"))
            required_cols = [
                (oc, ["order_no"]), (ic, ["order_id", "sr_no"]),
                (sc, ["order_item_id", "size_code", "ordered_qty"]),
                (dc, ["order_size_id", "dispatched_size", "qty", "dispatch_date"]),
                (cc, ["order_size_id", "qty"])
            ]
            for mapping, names in required_cols:
                missing = [n for n in names if n not in mapping]
                if missing:
                    raise ValueError("Backup માં જરૂરી status columns નથી: " + ", ".join(missing))

            def col(mapping, key, alias):
                return f'{alias}."{mapping[key]}"'
            join = (f' FROM orders o JOIN order_items i ON {col(ic,"order_id","i")}={col(oc,"id","o")} '
                    f'JOIN order_item_sizes s ON {col(sc,"order_item_id","s")}={col(ic,"id","i")} ')
            key_select = (f'{col(oc,"order_no","o")} AS order_no, '
                          f'{col(ic,"sr_no","i")} AS sr_no, {col(sc,"size_code","s")} AS size_code')
            dispatch_sql = (f'SELECT {key_select}, {col(dc,"dispatched_size","d")} AS dispatched_size, '
                            f'{col(dc,"qty","d")} AS qty, {col(dc,"dispatch_date","d")} AS dispatch_date, '
                            f'{col(dc,"details","d") if "details" in dc else "''"} AS details, '
                            f'{col(dc,"invoice_number","d") if "invoice_number" in dc else "''"} AS invoice_number, '
                            f'{col(dc,"created_at","d") if "created_at" in dc else "NULL"} AS created_at '
                            + join + f'JOIN order_dispatches d ON {col(dc,"order_size_id","d")}={col(sc,"id","s")}')
            dispatch_rows = [dict(r) for r in source.execute(dispatch_sql)]
            cancel_sql = (f'SELECT {key_select}, {col(cc,"qty","c")} AS qty, '
                          f'{col(cc,"details","c") if "details" in cc else "''"} AS details, '
                          f'{col(cc,"cancelled_at","c") if "cancelled_at" in cc else "NULL"} AS cancelled_at '
                          + join + f'JOIN order_size_cancellations c ON {col(cc,"order_size_id","c")}={col(sc,"id","s")}')
            cancel_rows = [dict(r) for r in source.execute(cancel_sql)]
            order_cancel = {int(r[0]): int(r[1] or 0) for r in source.execute(
                f'SELECT "{oc["order_no"]}", "{oc["cancelled"]}" FROM orders'
                if "cancelled" in oc else f'SELECT "{oc["order_no"]}", 0 FROM orders')}
            size_cancel = {}
            if "cancelled" in sc:
                for r in source.execute(
                    f'SELECT {key_select}, {col(sc,"cancelled","s")} AS cancelled' + join):
                    size_cancel[(int(r["order_no"]), int(r["sr_no"]), str(r["size_code"]))] = int(r["cancelled"] or 0)
        finally:
            source.close()

    live_tables = set(inspect(engine).get_table_names())
    for t in ("orders", "order_items", "order_item_sizes", "order_dispatches", "order_size_cancellations"):
        if t not in live_tables:
            raise RuntimeError(f"Live database માં {t} table નથી.")

    inserted_dispatch = inserted_cancel = skipped = 0
    with engine.begin() as conn:
        # Build stable logical key -> live size ID mapping from the CURRENT database.
        live_rows = conn.execute(text("""
            SELECT o.order_no, i.sr_no, s.size_code, s.id AS size_id
            FROM orders o JOIN order_items i ON i.order_id=o.id
            JOIN order_item_sizes s ON s.order_item_id=i.id
        """)).mappings().all()
        live_map = {(int(r["order_no"]), int(r["sr_no"]), str(r["size_code"])): int(r["size_id"])
                    for r in live_rows}

        mapped_dispatch, mapped_cancel = [], []
        for r in dispatch_rows:
            key = (int(r["order_no"]), int(r["sr_no"]), str(r["size_code"]))
            size_id = live_map.get(key)
            if size_id is None:
                skipped += 1; continue
            mapped_dispatch.append((size_id, r))
        for r in cancel_rows:
            key = (int(r["order_no"]), int(r["sr_no"]), str(r["size_code"]))
            size_id = live_map.get(key)
            if size_id is None:
                skipped += 1; continue
            mapped_cancel.append((size_id, r))

        # Only these two status-history tables are replaced.
        conn.execute(text("DELETE FROM order_dispatches"))
        conn.execute(text("DELETE FROM order_size_cancellations"))
        for size_id, r in mapped_dispatch:
            values = {"sid": size_id, "ds": r["dispatched_size"], "qty": int(r["qty"]),
                      "dd": r["dispatch_date"], "details": r.get("details") or "",
                      "invoice": r.get("invoice_number") or "", "created": r.get("created_at")}
            conn.execute(text("""INSERT INTO order_dispatches
                (order_size_id, dispatched_size, qty, dispatch_date, details, invoice_number, created_at)
                VALUES (:sid,:ds,:qty,:dd,:details,:invoice,COALESCE(:created,CURRENT_TIMESTAMP))"""), values)
            inserted_dispatch += 1
        for size_id, r in mapped_cancel:
            conn.execute(text("""INSERT INTO order_size_cancellations
                (order_size_id, qty, details, cancelled_at)
                VALUES (:sid,:qty,:details,COALESCE(:cancelled_at,CURRENT_TIMESTAMP))"""),
                {"sid": size_id, "qty": int(r["qty"]), "details": r.get("details") or "",
                 "cancelled_at": r.get("cancelled_at")})
            inserted_cancel += 1

        # Sync only the two cancellation flags that directly affect pending status.
        for order_no, flag in order_cancel.items():
            conn.execute(text("UPDATE orders SET cancelled=:flag WHERE order_no=:no"),
                         {"flag": flag, "no": order_no})
        for key, flag in size_cancel.items():
            size_id = live_map.get(key)
            if size_id is not None:
                conn.execute(text("UPDATE order_item_sizes SET cancelled=:flag WHERE id=:sid"),
                             {"flag": flag, "sid": size_id})

    return {"dispatched_records": inserted_dispatch, "cancellation_records": inserted_cancel,
            "unmatched_status_records_skipped": skipped}

def page_settings():
    st.title("Utilities / Admin Panel")
    if not is_admin():
        st.error("Utilities ફક્ત Main Admin માટે ઉપલબ્ધ છે.")
        return
    user_tab, backup_tab = st.tabs(["User Name & Password", "Backup & Restore"])
    with user_tab:
        page_users()
    with backup_tab:
        page_backup_restore()
    
def page_backup_restore():
    st.title("Backup & Restore")
    restore_notice = st.session_state.pop("restore_success_notice", None)
    if restore_notice:
        st.success(restore_notice)
    st.subheader("Automatic Server Backup (.db)")
    backup_dir, latest_backup, backup_error = get_server_backup_status()
    st.write("**Automatic backup frequency:** દર 1 કલાકે")
    st.write(f"**Server backup folder path:** `{backup_dir}`")
    st.write(f"**Latest backup date & time (IST):** {latest_backup.get('created_at') if latest_backup else 'હજુ backup બન્યું નથી'}")
    st.write(f"**Latest backup file:** `{latest_backup.get('path') if latest_backup else 'Not available'}`")
    if latest_backup:
        st.success("Automatic server backup કાર્યરત છે.")
    elif backup_error:
        st.error(f"Automatic backup error: {backup_error.get('last_error', 'Unknown error')}")
    else:
        st.info("પ્રથમ automatic backup તૈયાર થઈ રહ્યું છે. થોડા સમય પછી આ વિભાગમાં path અને time દેખાશે.")
    if str(backup_dir).startswith(str(BASE)):
        st.warning("આ backup app server ના local folder માં છે. Render પર persistent storage માટે Disk mount path `/var/data` અથવા `BACKUP_DIR` environment variable configure કરો; નહિંતર redeploy/restart પછી local backup ખોવાઈ શકે છે.")
    st.caption("જૂના automatic backup files 30 દિવસ પછી આપમેળે સાફ થશે.")
    st.divider()
    st.subheader("Database Status")
    st.write(f"Database engine: **{engine.dialect.name}**")
    st.write(f"Database URL configured: **{'Yes' if db_url() else 'No — local SQLite mode'}**")
    if engine.dialect.name=="sqlite":
        st.warning("Local SQLite mode છે. Streamlit Cloud પર permanent/shared data માટે managed PostgreSQL અને DATABASE_URL configure કરવું જરૂરી છે.")
    st.divider()
    st.divider()
    st.subheader("1. Full Backup Download")
    st.write("Full Backup ZIP માં 1) Full Restore JSON, 2) Database File (.db), અને 3) Party Master ની latest Export Parties CSV — ત્રણેય files સામેલ છે. Full Restore JSON માં Party, Agent, SKU, Orders, Pending, Dispatched, History, Cancelled અને User Access data સામેલ છે.")
    st.info("Restore કર્યા પછી જૂના backup માં જે user accounts, roles અને login credentials હતા તે જ પાછા આવશે. Password સુરક્ષિત hash સ્વરૂપે સાચવાય છે; ZIP માં plaintext password રાખવામાં આવતો નથી, પરંતુ restore પછી એ જ password થી login થઈ શકશે.")
    # Do not rebuild large backup artifacts on every Streamlit rerun.
    # Generate only after the admin explicitly requests a download.
    backup_col, db_col, csv_col = st.columns(3)
    with backup_col:
        if st.button("Prepare Full Backup ZIP", key="prepare_full_backup_zip", use_container_width=True):
            try:
                with st.spinner("Full Backup ZIP તૈયાર થઈ રહી છે..."):
                    st.session_state["prepared_full_backup_zip"] = make_full_backup()
                st.success("Full Backup ZIP તૈયાર છે. હવે Download બટન દબાવો.")
            except Exception as e:
                st.error(f"Backup બનાવવામાં સમસ્યા: {e}")
        if st.session_state.get("prepared_full_backup_zip"):
            st.download_button("⬇️ Download Full Backup ZIP", st.session_state["prepared_full_backup_zip"],
                file_name=f"shubhvastra_backup_{date.today().isoformat()}.zip", mime="application/zip",
                key="download_prepared_full_backup_zip", use_container_width=True)
    with db_col:
        if st.button("Prepare Database (.db)", key="prepare_manual_db_backup", use_container_width=True):
            try:
                with st.spinner("Database snapshot તૈયાર થઈ રહ્યો છે..."):
                    st.session_state["prepared_manual_db_backup"] = make_sqlite_database_backup()
                st.success("Database snapshot તૈયાર છે.")
            except Exception as e:
                st.error(f"Database backup બનાવવામાં સમસ્યા: {e}")
        if st.session_state.get("prepared_manual_db_backup"):
            st.download_button("⬇️ Download Database (.db)", st.session_state["prepared_manual_db_backup"],
                file_name=f"shubhvastra_database_{date.today().isoformat()}.db", mime="application/vnd.sqlite3",
                key="download_prepared_manual_db_backup", use_container_width=True)
    with csv_col:
        if st.button("Prepare Parties CSV", key="prepare_parties_csv", use_container_width=True):
            try:
                st.session_state["prepared_parties_csv"] = make_party_master_csv()
                st.success("Parties CSV તૈયાર છે.")
            except Exception as e:
                st.error(f"CSV બનાવવામાં સમસ્યા: {e}")
        if st.session_state.get("prepared_parties_csv"):
            st.download_button("⬇️ Download Parties CSV", st.session_state["prepared_parties_csv"],
                file_name=f"export_parties_{date.today().isoformat()}.csv", mime="text/csv",
                key="download_prepared_parties_csv", use_container_width=True)
    st.divider()
    st.subheader("2. Restore / Upload Previous Backup")
    st.warning("Restore કરવાથી uploaded backup માંથી હાલના database માં ન હોય તેવા records જ ઉમેરાશે. હાલના records delete કે overwrite નહીં થાય. Duplicate primary/unique key records ફરી ઉમેરાશે નહીં.")
    uploaded_backup = st.file_uploader("Backup ZIP અથવા database file (.db, .sqlite, .sqlite3) upload કરો", type=["zip", "db", "sqlite", "sqlite3"], key="full_backup_restore")
    confirm_restore = st.checkbox("હું સમજું છું કે Restore ફક્ત નવા records ઉમેરશે; હાલનો data delete/overwrite નહીં થાય.", key="confirm_full_restore")
    if st.button("Restore Uploaded Backup", type="primary", disabled=(uploaded_backup is None or not confirm_restore)):
        try:
            counts = restore_full_backup(uploaded_backup.getvalue(), uploaded_backup.name)
            get_parties.clear(); get_skus.clear(); _dashboard_performance_data.clear()
            st.session_state["restore_success_notice"] = (
                "Backup Restore પૂર્ણ થયું. ઉમેરાયેલા records: " +
                " · ".join(f"{name}: {count}" for name, count in counts.items() if name != "recovery_records_saved") +
                f". Recovery table માં સુરક્ષિત રાખેલા orphan records: {counts.get('recovery_records_saved', 0)}. "
                "આ records ને ખોટા Order સાથે જોડવામાં આવ્યા નથી; Admin દ્વારા તપાસ જરૂરી છે."
            )
            st.rerun()
        except Exception as e:
            st.error(f"Restore નિષ્ફળ ગયું: {e}")
    st.divider()
    st.subheader("3. માત્ર Dispatched / Pending Status Update")
    st.info("આ વિકલ્પ backup માંથી ફક્ત Dispatched, Cancellation અને સંબંધિત status flags અપડેટ કરશે. Party Master, SKU, Order details, Users અને અન્ય કોઈ data બદલાશે નહીં.")
    status_backup = st.file_uploader("જૂની database (.db) અથવા Full Backup ZIP upload કરો", type=["zip", "db", "sqlite", "sqlite3"], key="dispatch_status_only_upload")
    confirm_status = st.checkbox("હું ખાતરી આપું છું કે ફક્ત Dispatch / Cancellation status જ update કરવો છે.", key="confirm_dispatch_status_only")
    if st.button("માત્ર Dispatch Status Update કરો", type="primary", key="dispatch_status_only_button",
                 disabled=(status_backup is None or not confirm_status)):
        try:
            with st.spinner("જૂની database સાથે Dispatch Status સરખાવી રહ્યા છીએ..."):
                status_counts = restore_dispatch_status_only(status_backup.getvalue(), status_backup.name)
            get_parties.clear(); get_skus.clear(); _dashboard_performance_data.clear()
            st.success("માત્ર Dispatch Status update થયું: " +
                       " · ".join(f"{k}: {v}" for k, v in status_counts.items()))
        except Exception as e:
            st.error(f"Dispatch Status Update નિષ્ફળ ગયું: {e}")

    st.caption("નોંધ: .db/.sqlite/.sqlite3 અથવા app દ્વારા બનાવેલી Full Backup ZIP upload કરો. Restore પહેલાં database integrity અને જરૂરી tables ચકાસવામાં આવે છે. Restore હાલના live records ને delete કે overwrite કરતું નથી; matching records map કરીને ફક્ત missing records ઉમેરે છે. Uploaded .db અને અલગ Export Parties CSV files માં કોઈ ફેરફાર કરવામાં આવતો નથી. .rar અને CSV restore માટે supported નથી.")


# Apply navigation requests before creating the navigation widget, so edit buttons
# never mutate a Streamlit widget key after that widget has been instantiated.
if "pending_page" in st.session_state:
    st.session_state["main_navigation"] = st.session_state.pop("pending_page")
    st.session_state["page"] = st.session_state["main_navigation"]

header()
if not require_login():
    if int(one("SELECT COUNT(*) AS n FROM users WHERE role='admin' AND active=1")["n"]) == 0:
        show_first_admin_setup()
    else:
        show_login()
    st.stop()

user=current_user()
role_name = str(user.get("role", "staff")).lower()
if role_name == "admin":
    menu=["Dashboard","Party Master","New Order","Pending to Dispatched","Dispatched Details","Order Reports","Utilities"]
elif role_name == "member":
    menu=["Dashboard","Party Master","New Order","Pending to Dispatched","Dispatched Details","Order Reports","Utilities"]
elif role_name == "agent":
    menu=["My Dashboard","My Party Pending Orders","Total Dispatched Orders","Total Cancle Orders"]
else:
    # Staff is read-only for reports; no order creation, dispatch actions, history or full reports.
    menu=["Dashboard","Pending to Dispatched","Dispatched Details"]
# Navigation appears in a horizontal row below the brand header on desktop and mobile.
# Keep role-specific menus and submenu permissions unchanged.
def _sync_top_navigation():
    selected = st.session_state.get("top_main_navigation")
    if selected:
        st.session_state["main_navigation"] = selected
        st.session_state["page"] = selected

current_page = st.session_state.get("page", menu[0])
if current_page not in menu:
    current_page = menu[0]
if st.session_state.get("main_navigation") not in menu:
    st.session_state["main_navigation"] = current_page

st.markdown("""<style>
/* SHUBHVASTRA navigation: force readable white labels and remove radio markers */
div[data-testid="st-key-top_navigation"]{
  background:linear-gradient(110deg,#123653 0%,#1b5875 100%)!important;
  border:1px solid #214e6b!important;border-radius:12px!important;
  padding:7px 10px!important;margin:0 0 10px!important;
  box-shadow:0 3px 12px rgba(17,49,74,.09)!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"]{
  margin:0!important;padding:0!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] > label{
  display:none!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radiogroup"]{
  display:flex!important;flex-wrap:wrap!important;gap:6px!important;
  align-items:center!important;margin:0!important;padding:0!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"]{
  appearance:none!important;-webkit-appearance:none!important;
  display:inline-flex!important;align-items:center!important;justify-content:center!important;
  background:rgba(255,255,255,.10)!important;
  border:1px solid rgba(255,255,255,.35)!important;border-radius:7px!important;
  padding:7px 12px!important;margin:0!important;min-height:34px!important;
  min-width:0!important;box-shadow:none!important;cursor:pointer!important;
  color:#fff!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"]::before,
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"]::after{
  display:none!important;content:none!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] input,
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] svg,
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [data-testid="stRadioButton"],
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"] > div:first-child{
  display:none!important;visibility:hidden!important;width:0!important;height:0!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"],
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"] *,
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] label,
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] label *,
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] p,
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] span{
  color:#ffffff!important;
  -webkit-text-fill-color:#ffffff!important;
  font-size:13px!important;font-weight:650!important;
  margin:0!important;white-space:nowrap!important;text-decoration:none!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"][aria-checked="true"]{
  background:#c32682!important;border:1px solid #f08ac3!important;
  color:#ffffff!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"][aria-checked="true"] *,
div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"][aria-checked="true"] span{
  color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stButton"]{margin:0!important;padding:0!important;}
div[data-testid="st-key-top_navigation"] [data-testid="stButton"] button{
  min-height:34px!important;padding:5px 13px!important;border-radius:7px!important;
  border:1px solid #d5e2eb!important;background:#fff!important;color:#183750!important;
  font-size:12px!important;font-weight:650!important;
}
div[data-testid="st-key-top_navigation"] [data-testid="stVerticalBlock"]{gap:5px!important;}
div[data-testid="st-key-top_navigation"] [data-testid="stHorizontalBlock"]{gap:6px!important;align-items:center!important;}
div[data-testid="st-key-top_navigation"] [data-testid="stSelectbox"]{max-width:360px!important;margin-top:2px!important;}
div[data-testid="st-key-top_navigation"] [data-testid="stSelectbox"] label{display:none!important;}
div[data-testid="st-key-top_navigation"] [data-testid="stSelectbox"] [data-baseweb="select"]>div{
  min-height:34px!important;border-radius:7px!important;border:1px solid #d4e0e9!important;
  background:#fff!important;color:#173b5c!important;
}
/* Top navigation action buttons: keyed wrapper selectors for Streamlit versions. */
div[class*="st-key-top_navigation_logout"] button,
div[data-testid="st-key-top_navigation_logout"] button{
  background:#b42318!important;background-color:#b42318!important;
  border:1px solid #8f1d16!important;
  color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;
  font-weight:750!important;border-radius:9px!important;
  box-shadow:0 2px 6px rgba(180,35,24,.22)!important;
}
div[class*="st-key-top_navigation_logout"] button:hover,
div[data-testid="st-key-top_navigation_logout"] button:hover{
  background:#8f1d16!important;background-color:#8f1d16!important;
  border-color:#741710!important;color:#ffffff!important;
}
div[class*="st-key-top_navigation_database_backup"] button,
div[data-testid="st-key-top_navigation_database_backup"] button{
  background:#1769aa!important;background-color:#1769aa!important;
  border:1px solid #10558c!important;
  color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;
  font-weight:750!important;border-radius:9px!important;
  box-shadow:0 2px 6px rgba(23,105,170,.22)!important;
}
div[class*="st-key-top_navigation_database_backup"] button:hover,
div[data-testid="st-key-top_navigation_database_backup"] button:hover{
  background:#10558c!important;background-color:#10558c!important;
  border-color:#0b416d!important;color:#ffffff!important;
}
@media(max-width:700px){
  div[data-testid="st-key-top_navigation"]{padding:7px!important;margin:0 0 10px!important;}
  div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radiogroup"]{gap:5px!important;}
  div[data-testid="st-key-top_navigation"] [data-testid="stRadio"] [role="radio"]{padding:6px 9px!important;min-height:32px!important;}
}
</style>""",unsafe_allow_html=True)

with st.container(key="top_navigation"):
    nav_col, action_col = st.columns([10, 2.4], gap="small")
    with nav_col:
        page = st.radio(
            "Navigation", menu,
            index=menu.index(st.session_state.get("main_navigation", current_page)),
            horizontal=True, key="top_main_navigation",
            label_visibility="collapsed", on_change=_sync_top_navigation
        )
    with action_col:
        # Keep the two actions side-by-side. Backup is deliberately admin-only.
        if is_admin():
            backup_action_col, logout_action_col = st.columns(2, gap="small")
            with backup_action_col:
                if st.button("⬇ Backup", key="top_navigation_prepare_backup",
                             use_container_width=True, help="Prepare a current .db snapshot for download"):
                    try:
                        _nav_backup_date = datetime.now(ZoneInfo("Asia/Kolkata")).date()
                        st.session_state["top_nav_db_backup_bytes"] = make_sqlite_database_backup()
                        st.session_state["top_nav_db_backup_name"] = f"shubhvastra_database_{_nav_backup_date.isoformat()}.db"
                    except Exception as _nav_backup_error:
                        st.error(f"Backup error: {_nav_backup_error}")
                if st.session_state.get("top_nav_db_backup_bytes"):
                    st.download_button(
                        "Download .db",
                        data=st.session_state["top_nav_db_backup_bytes"],
                        file_name=st.session_state.get("top_nav_db_backup_name", "shubhvastra_database.db"),
                        mime="application/vnd.sqlite3",
                        key="top_navigation_database_backup_download",
                        use_container_width=True,
                        help="Download prepared complete database snapshot"
                    )
            with logout_action_col:
                if st.button("Logout", key="top_navigation_logout", use_container_width=True):
                    st.session_state.pop("authenticated_user", None)
                    st.session_state.pop("main_navigation", None)
                    st.session_state.pop("top_main_navigation", None)
                    st.rerun()
        else:
            # Non-admin users only see Logout; no backup control is rendered.
            if st.button("Logout", key="top_navigation_logout", use_container_width=True):
                st.session_state.pop("authenticated_user", None)
                st.session_state.pop("main_navigation", None)
                st.session_state.pop("top_main_navigation", None)
                st.rerun()

    # Contextual submenu is rendered immediately below the selected main menu.
    if page == "Pending to Dispatched":
        if role_name == "staff":
            dispatch_options = ["Party Wise Pending Report", "Agent Wise Pending Report", "SKU Wise Pending Report"]
        else:
            dispatch_options = ["Pending to Dispatch Order", "Party Wise Pending Report", "Agent Wise Pending Report", "SKU Wise Pending Report"]
        dispatch_choice = st.selectbox("Pending to Dispatched", dispatch_options, key="top_pending_dispatch_submenu")
        util_choice = ""
        dispatched_choice = ""
    elif page == "Utilities":
        util_options = ["Order History / Order List"]
        if role_name in ("admin", "member"):
            util_options.extend(["Item Master", "Agent Master"])
        util_options.append("Cancelled Orders")
        if is_admin():
            util_options.extend(["Admin Panel", "Backup & Restore"])
        util_choice = st.selectbox("Utilities", util_options, key="top_utilities_submenu")
        dispatch_choice = ""
        dispatched_choice = ""
    elif page == "Dispatched Details":
        dispatched_options = ["Party Wise Dispatched History", "Agent Wise Dispatched History"]
        dispatched_choice = st.selectbox("Dispatched Details", dispatched_options, key="top_dispatched_details_submenu")
        util_choice = ""
        dispatch_choice = ""
    else:
        util_choice = ""
        dispatch_choice = ""
        dispatched_choice = ""


st.session_state["page"]=page
if role_name == "agent":
    if page == "My Dashboard": page_agent_portal("dashboard")
    elif page == "My Party Pending Orders": page_agent_portal("pending")
    elif page == "Total Dispatched Orders": page_agent_portal("dispatched")
    elif page == "Total Cancle Orders": page_agent_portal("cancelled")
elif page=="Dashboard": page_dashboard()
elif page=="Party Master": page_parties()
elif page=="New Order":
    if role_name not in ("admin", "member"):
        st.error("આ વિભાગ માટે પરવાનગી નથી.")
    elif role_name == "member":
        st.session_state.pop("edit_order_id", None)
        page_order_form(None)
    else:
        page_order_form(st.session_state.get("edit_order_id"))
elif page=="Utilities" and util_choice == "Item Master" and role_name in ("admin", "member"): page_sku()
elif page=="Utilities" and util_choice == "Agent Master" and role_name in ("admin", "member"): page_agents()
elif page=="Utilities" and util_choice == "Order History / Order List":
    page_orders()
elif page=="Utilities" and util_choice == "Cancelled Orders": page_cancelled_orders()
elif page=="Dispatched Details": page_dispatched_details("party" if dispatched_choice == "Party Wise Dispatched History" else "agent")
elif page=="Utilities" and util_choice == "Admin Panel" and is_admin():
    st.title("Admin Panel")
    page_users()
elif page=="Utilities" and util_choice == "Backup & Restore" and is_admin(): page_backup_restore()
elif page=="Pending to Dispatched":
    page_dispatch({"Pending to Dispatch Order":"dispatch", "Party Wise Pending Report":"party", "Agent Wise Pending Report":"agent", "SKU Wise Pending Report":"sku"}.get(dispatch_choice,"dispatch"))
elif page=="Order Reports":
    if role_name == "staff": st.error("Staff ને Order Reports access નથી.")
    else: page_reports()


st.markdown(f"<div style='text-align:center;color:#8b98a9;font-size:11px;padding:20px'>SHUBHVASTRA · Secure Login · {user['role'].title()}</div>",unsafe_allow_html=True)
