
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="AI Trading Assistant",
    page_icon="📈",
    layout="wide"
)

st.title("📈 AI Trading Assistant")
st.caption("Groww + Mudrex | Demo & Paper Trading")

st.info("Demo Mode: ये Sample Data है, Live Market Data नहीं।")

capital = 10000

col1, col2, col3 = st.columns(3)
col1.metric("Virtual Capital", "₹10,000")
col2.metric("Trading Platform", "Groww + Mudrex")
col3.metric("Mode", "Paper Trading")

st.divider()

st.subheader("📊 Crypto Market Watch")

data = pd.DataFrame({
    "Asset": ["BTC", "ETH", "SOL"],
    "Demo Price (₹)": [8000000, 250000, 12000],
    "Signal": ["HOLD", "BUY (Demo)", "HOLD"]
})

st.dataframe(data, use_container_width=True)

st.subheader("🧠 Trading Strategy")
st.write("EMA 20 / EMA 50 + RSI")
st.write("यहाँ अभी कोई Live Indicator या Verified Signal नहीं है।")

st.subheader("💰 Paper Trading Calculator")

asset = st.selectbox("Select Asset", ["BTC", "ETH", "SOL"])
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

st.warning(
    "यह शुरुआती Demo Dashboard है। "
    "इसमें Live Data और Automatic Orders अभी जुड़े नहीं हैं।"
)
