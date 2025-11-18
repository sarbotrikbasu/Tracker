import streamlit as st
import requests
from datetime import datetime
import pandas as pd
from streamlit_autorefresh import st_autorefresh

# ============================
# CONFIG
# ============================

API_BASE = "http://localhost:8000/api"

st.set_page_config(
    page_title="MT5 Portfolio Dashboard",
    page_icon="📈",
    layout="wide"
)

# ============================
# HELPER FUNCTIONS
# ============================

def fetch(endpoint):
    """Fetch data from FastAPI backend safely."""
    try:
        response = requests.get(f"{API_BASE}/{endpoint}", timeout=5)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error fetching {endpoint}: {response.text}")
            return None
    except Exception as e:
        st.error(f"Server unreachable: {e}")
        return None


def refresh_data():
    """Fetch all dashboard data and store them in session_state."""
    # Use try/except to avoid aborting the entire run if one endpoint fails
    try:
        st.session_state.connection = fetch("connection-status")
    except Exception:
        st.session_state.connection = None
    try:
        st.session_state.account = fetch("account-info")
    except Exception:
        st.session_state.account = None
    try:
        st.session_state.positions = fetch("positions")
    except Exception:
        st.session_state.positions = None
    try:
        st.session_state.history = fetch("history?days=7")
    except Exception:
        st.session_state.history = None


# ============================
# SIDEBAR CONTROLS
# ============================

st.sidebar.header("⚙️ Settings")

auto_refresh = st.sidebar.checkbox("Auto-refresh every 5 seconds", value=False)

# Safe Streamlit auto-refresh mechanism
if auto_refresh:
    # st_autorefresh returns an integer counter — we don't need the value, only the rerun behavior.
    st_autorefresh(interval=5000, key="mt5_refresh")
    # IMPORTANT: on every rerun while auto_refresh is True, re-fetch data
    refresh_data()

# Manual refresh button
if st.sidebar.button("🔄 Manual Refresh"):
    refresh_data()

# Initialize state on first load
if "connection" not in st.session_state:
    refresh_data()

# ============================
# HEADER
# ============================

st.title("📊 MT5 Portfolio Tracker (Streamlit Frontend)")
st.write("Connected to FastAPI backend")

# ============================
# CONNECTION STATUS
# ============================

conn = st.session_state.get("connection")

if conn and conn.get("connected", False):
    st.success("🟢 MT5 Connected")
else:
    st.error("🔴 MT5 Not Connected")

st.write("---")

# ============================
# ACCOUNT INFORMATION
# ============================

st.subheader("📁 Account Information")

acc = st.session_state.get("account")

if acc:
    col1, col2, col3, col4 = st.columns(4)

    # protect from missing keys
    balance = acc.get("balance", 0.0)
    currency = acc.get("currency", "")
    equity = acc.get("equity", 0.0)
    free_margin = acc.get("free_margin", 0.0)
    margin_level = acc.get("margin_level", 0.0)
    profit = acc.get("profit", 0.0)
    leverage = acc.get("leverage", "")
    server = acc.get("server", "")

    col1.metric("Balance", f"{balance:.2f} {currency}")
    col2.metric("Equity", f"{equity:.2f}")
    col3.metric("Free Margin", f"{free_margin:.2f}")
    col4.metric("Margin Level", f"{margin_level:.2f}%")

    col1, col2, col3 = st.columns(3)
    col1.metric("Profit", f"{profit:.2f}")
    col2.metric("Leverage", f"{leverage}")
    col3.metric("Server", server)
else:
    st.warning("Account info unavailable")

st.write("---")

# ============================
# OPEN POSITIONS
# ============================

st.subheader("📌 Open Positions")

positions = st.session_state.get("positions")

if positions:
    df_positions = pd.DataFrame(positions)
    if "time" in df_positions.columns:
        df_positions["time"] = df_positions["time"].apply(
            lambda x: datetime.fromtimestamp(x).strftime("%Y-%m-%d %H:%M:%S") if pd.notnull(x) else ""
        )
    st.dataframe(df_positions)   # Compatible with older Streamlit versions
else:
    st.info("No open positions")

st.write("---")

# ============================
# TRADE HISTORY
# ============================

st.subheader("📜 Trade History (Last 7 Days)")

history = st.session_state.get("history")

if history:
    df_hist = pd.DataFrame(history)
    if "time" in df_hist.columns:
        df_hist["time"] = df_hist["time"].apply(
            lambda x: datetime.fromtimestamp(x).strftime("%Y-%m-%d %H:%M:%S") if pd.notnull(x) else ""
        )
    st.dataframe(df_hist)
else:
    st.info("No trades found in the last 7 days")

st.write("---")

# ============================
# FOOTER
# ============================

st.caption("Powered by FastAPI + Streamlit + MetaTrader5")
