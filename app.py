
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
st.caption("Groww + Mudrex | Live Market Data | Paper Trading")

st.info("Live prices are quoted in USDT, not INR. No real orders are placed.")

@st.cache_data(ttl=60)
def get_market_data():
    end_time = int(time.time())
    start_time = end_time - (60 * 60 * 24)

    url = "https://trade.mudrex.com/fapi/v1/price/kline"

    params = {
        "assets": "BTC/USDT,ETH/USDT,SOL/USDT",
        "aggregation": "1h",
        "start_time": start_time,
        "end_time": end_time
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()

if st.button("Refresh Market Data"):
    get_market_data.clear()

try:
    result = get_market_data()
    market = result.get("data", result)

    rows = []

    for symbol in ["btc/usdt", "eth/usdt", "sol/usdt"]:
        candles = market.get(symbol, [])

        if candles:
            latest = candles[-1]
            rows.append({
                "Asset": symbol.upper(),
                "Latest Candle Close (USDT)": float(latest[4]),
                "Candle Time (UTC)": pd.to_datetime(
                    latest[0], unit="s", utc=True
                )
            })

    if rows:
        df = pd.DataFrame(rows)
        st.subheader("Live Market Data")
        st.dataframe(df, use_container_width=True)
        st.caption("Latest available 1-hour candle close; not necessarily the instant ticker price.")
    else:
        st.warning("No candle data returned. Check supported symbols and API response.")

except Exception as error:
    st.error("Market data could not be loaded.")
    st.caption(str(error))

st.divider()

st.subheader("💰 Paper Trading Calculator")
st.write("Virtual Capital: ₹10,000")

asset = st.selectbox("Asset", ["BTC", "ETH", "SOL"])
entry = st.number_input("Entry Price (₹)", min_value=0.0, value=1000.0)
quantity = st.number_input("Quantity", min_value=0.0, value=0.01)
stop_loss = st.number_input("Stop Loss (₹)", min_value=0.0, value=950.0)
target = st.number_input("Target (₹)", min_value=0.0, value=1100.0)

if st.button("Calculate Paper Trade"):
    investment = entry * quantity
    risk = (entry - stop_loss) * quantity
    reward = (target - entry) * quantity

    st.write(f"Asset: {asset}")
    st.write(f"Virtual Investment: ₹{investment:.2f}")
    st.write(f"Potential Loss: ₹{risk:.2f}")
    st.write(f"Potential Profit: ₹{reward:.2f}")

st.warning("Paper Trading only. No live trading or automatic orders.")
