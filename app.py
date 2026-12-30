
import streamlit as st
import pandas as pd
import requests
import time

st.set_page_config(
    page_title="AI Trading Assistant",
    page_icon="📈",
    layout="wide"
)

st.title("📈 AI Trading Assistant")
st.caption("Groww + Mudrex | Paper Trading Dashboard")

st.info("Demo Mode: No real orders will be placed.")

# Virtual Capital
capital = 10000

col1, col2, col3 = st.columns(3)
col1.metric("Virtual Capital", "₹10,000")
col2.metric("Trading Mode", "Paper Trading")
col3.metric("Status", "Testing")

# Define function BEFORE calling it
@st.cache_data(ttl=60)
def get_market_data():
    url = "https://trade.mudrex.com/fapi/v1/price/kline"

    end_time = int(time.time())
    start_time = end_time - (7 * 86400)

    params = {
        "assets": "BTC/USDT,ETH/USDT,SOL/USDT",
        "aggregation": "1h",
        "start_time": start_time,
        "end_time": end_time
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()
    return response.json()


st.divider()
st.subheader("🌐 Mudrex Market Data")

if st.button("Refresh Market Data"):
    get_market_data.clear()

try:
    result = get_market_data()

    st.success("API request completed.")
    st.write("API Response Preview:")
    st.json(result)

except requests.exceptions.RequestException as error:
    st.error("Market API connection failed.")
    st.caption(str(error))

except Exception as error:
    st.error("Unexpected error occurred.")
    st.caption(str(error))


st.divider()
st.subheader("💰 Paper Trading Calculator")
st.write("Available Virtual Capital: ₹10,000")

asset = st.selectbox(
    "Select Asset",
    ["BTC", "ETH", "SOL"]
)

entry = st.number_input(
    "Entry Price (₹)",
    min_value=0.0,
    value=1000.0
)

quantity = st.number_input(
    "Quantity",
    min_value=0.0,
    value=0.01
)

stop_loss = st.number_input(
    "Stop Loss (₹)",
    min_value=0.0,
    value=950.0
)

target = st.number_input(
    "Target (₹)",
    min_value=0.0,
    value=1100.0
)

if st.button("Calculate Paper Trade"):
    investment = entry * quantity
    risk = (entry - stop_loss) * quantity
    reward = (target - entry) * quantity

    st.write(f"Asset: {asset}")
    st.write(f"Investment: ₹{investment:.2f}")
    st.write(f"Potential Loss: ₹{risk:.2f}")
    st.write(f"Potential Profit: ₹{reward:.2f}")

st.warning(
    "Paper Trading only. "
    "No automatic or real trading is enabled."
)


