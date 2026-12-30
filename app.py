from streamlit_autorefresh import st_autorefresh
import time
import requests
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

# ---------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="AI Trading Assistant",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------
# 2. PROFESSIONAL CSS
# ---------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0b1220;
        color: #f1f5f9;
    }

    [data-testid="stSidebar"] {
        background-color: #111c2e;
    }

    [data-testid="stMetric"] {
        background-color: #142238;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #263750;
    }

    div.stButton > button {
        width: 100%;
        border-radius: 9px;
        min-height: 42px;
    }

    h1, h2, h3 {
        color: #f8fafc;
    }

    @media (max-width: 600px) {
        .block-container {
            padding: 1rem 0.8rem;
        }
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------
# 3. HEADER
# ---------------------------------

st.title("📈 AI Trading Assistant")

st.caption(
    "Groww + Mudrex | Professional Market Dashboard"
)

st.success("PAPER TRADING MODE — No real orders")


# ---------------------------------
# 4. SIDEBAR
# ---------------------------------

st.sidebar.title("⚙️ Settings")

mode = st.sidebar.selectbox(
    "Trading Mode",
    ["Paper Trading", "Analysis Only"]
)

timeframe = st.sidebar.selectbox(
    "Timeframe",
    ["1h"]
)

selected_asset = st.sidebar.selectbox(
    "Select Cryptocurrency",
    ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
)

capital = st.sidebar.number_input(
    "Virtual Capital (₹)",
    min_value=1000,
    max_value=1000000,
    value=10000,
    step=1000
)

st.sidebar.divider()

st.sidebar.info(
    "Real trading is disabled. "
    "All calculations are for educational paper trading."
)


# ---------------------------------
# 5. MUDREX API
# ---------------------------------

@st.cache_data(ttl=60)
def get_market_data():

    url = "https://trade.mudrex.com/fapi/v1/price/kline"

    end_time = int(time.time())
    start_time = end_time - (7 * 86400)

    params = {
        "assets": "BTC/USDT,ETH/USDT,SOL/USDT",
        "aggregation": timeframe,
        "start_time": start_time,
        "end_time": end_time
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("success"):
        raise ValueError("Mudrex API returned unsuccessful response.")

    return result


# ---------------------------------
# 6. CONVERT API DATA INTO DATAFRAME
# ---------------------------------

def create_dataframe(raw_data):

    df = pd.DataFrame(
        raw_data,
        columns=[
            "Timestamp",
            "Open",
            "High",
            "Low",
            "Close",
            "Volume"
        ]
    )

    df["Timestamp"] = pd.to_datetime(
        df["Timestamp"],
        unit="s",
        utc=True
    )

    numeric_columns = [
        "Open", "High", "Low", "Close", "Volume"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df = df.dropna()
    df = df.sort_values("Timestamp")
    df = df.drop_duplicates("Timestamp")
    df = df.reset_index(drop=True)

    return df


# ---------------------------------
# 7. TECHNICAL INDICATORS
# ---------------------------------

def calculate_indicators(df):

    df = df.copy()

    df["EMA20"] = df["Close"].ewm(
        span=20,
        adjust=False
    ).mean()

    df["EMA50"] = df["Close"].ewm(
        span=50,
        adjust=False
    ).mean()

    delta = df["Close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean()

    avg_loss = loss.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean()

    rs = avg_gain / avg_loss

    df["RSI"] = 100 - (100 / (1 + rs))

    return df


# ---------------------------------
# 8. EDUCATIONAL SIGNAL
# ---------------------------------

def get_signal(df):

    if len(df) < 50:
        return "INSUFFICIENT DATA", "Need 50+ candles"

    latest = df.iloc[-1]

    if pd.isna(latest["RSI"]):
        return "WAIT", "RSI unavailable"

    if (
        latest["EMA20"] > latest["EMA50"]
        and latest["RSI"] > 50
    ):
        return "BULLISH", "Upward trend conditions"

    elif (
        latest["EMA20"] < latest["EMA50"]
        and latest["RSI"] < 50
    ):
        return "BEARISH", "Downward trend conditions"

    return "HOLD", "Mixed indicator conditions"


# ---------------------------------
# 9. REFRESH DATA
# ---------------------------------

# 9. AUTO REFRESH DATA

refresh_seconds = 60

st_autorefresh(
    interval=refresh_seconds * 1000,
    key="market_refresh"
)

if st.button("🔄 Refresh Market Data"):
    get_market_data.clear()
    st.rerun()

st.caption("Auto refresh: Every 60 seconds")

st.divider()


# ---------------------------------
# 10. LOAD DATA
# ---------------------------------

try:

    result = get_market_data()

    asset_ticks = result["data"]["asset_ticks"]

    market_data = {}

    for asset in ["btc/usdt", "eth/usdt", "sol/usdt"]:

        candles = asset_ticks.get(asset, [])

        if not candles:
            continue

        df = create_dataframe(candles)

        if len(df) == 0:
            continue

        df = calculate_indicators(df)

        market_data[asset] = df

    if not market_data:
        st.error("No market candles were received.")
        st.stop()

    st.caption(
        "Data source: Mudrex API | "
        "Refresh interval: 60 seconds"
    )

    # ---------------------------------
    # 11. MARKET OVERVIEW
    # ---------------------------------

    st.subheader("🌐 Market Overview")

    assets = [
        ("BTC/USDT", "btc/usdt"),
        ("ETH/USDT", "eth/usdt"),
        ("SOL/USDT", "sol/usdt")
    ]

    cols = st.columns(3)

    for col, (name, key) in zip(cols, assets):

        with col:

            if key not in market_data:
                st.warning(name + " unavailable")
                continue

            df = market_data[key]

            price = df["Close"].iloc[-1]

            if len(df) > 1:
                previous = df["Close"].iloc[-2]
                change = ((price - previous) / previous) * 100
            else:
                change = 0

            st.metric(
                name,
                f"{price:,.4f} USDT",
                f"{change:+.2f}%"
            )

    # ---------------------------------
    # 12. SELECTED ASSET ANALYSIS
    # ---------------------------------

    st.divider()

    st.subheader("📊 Technical Analysis")

    selected_key = selected_asset.lower()

    if selected_key not in market_data:
        st.warning("Selected asset data is unavailable.")
        st.stop()

    df = market_data[selected_key]

    latest = df.iloc[-1]

    signal, explanation = get_signal(df)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Current Price",
        f"{latest['Close']:,.4f}"
    )

    c2.metric(
        "EMA 20",
        f"{latest['EMA20']:,.4f}"
    )

    c3.metric(
        "EMA 50",
        f"{latest['EMA50']:,.4f}"
    )

    rsi_value = latest["RSI"]

    if pd.notna(rsi_value):
        c4.metric("RSI (14)", f"{rsi_value:.2f}")
    else:
        c4.metric("RSI (14)", "N/A")

    # ---------------------------------
    # 13. SIGNAL DISPLAY
    # ---------------------------------

    st.subheader("🤖 Indicator Analysis")

    if signal == "BULLISH":
        st.success("BULLISH — " + explanation)

    elif signal == "BEARISH":
        st.error("BEARISH — " + explanation)

    else:
        st.warning(signal + " — " + explanation)

    st.caption(
        "These are rule-based educational indicators, "
        "not guaranteed trading recommendations."
    )

    # ---------------------------------
    # 14. CANDLESTICK CHART
    # ---------------------------------

    st.subheader("🕯️ Price Chart")

    chart = go.Figure()

    chart.add_trace(
        go.Candlestick(
            x=df["Timestamp"],
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="Price"
        )
    )

    chart.add_trace(
        go.Scatter(
            x=df["Timestamp"],
            y=df["EMA20"],
            mode="lines",
            name="EMA 20",
            line=dict(color="#facc15", width=1.5)
        )
    )

    chart.add_trace(
        go.Scatter(
            x=df["Timestamp"],
            y=df["EMA50"],
            mode="lines",
            name="EMA 50",
            line=dict(color="#38bdf8", width=1.5)
        )
    )

    chart.update_layout(
        height=480,
        template="plotly_dark",
        xaxis_rangeslider_visible=False,
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(orientation="h"),
        autosize=True
    )

    st.plotly_chart(
        chart,
        use_container_width=True
    )

    # ---------------------------------
    # 15. RSI CHART
    # ---------------------------------

    st.subheader("📉 RSI Indicator")

    rsi_chart = go.Figure()

    rsi_chart.add_trace(
        go.Scatter(
            x=df["Timestamp"],
            y=df["RSI"],
            name="RSI 14",
            line=dict(color="#c084fc", width=2)
        )
    )

    rsi_chart.add_hline(
        y=70,
        line_dash="dash",
        line_color="red"
    )

    rsi_chart.add_hline(
        y=30,
        line_dash="dash",
        line_color="green"
    )

    rsi_chart.update_layout(
        height=260,
        template="plotly_dark",
        yaxis=dict(range=[0, 100]),
        margin=dict(l=10, r=10, t=20, b=10)
    )

    st.plotly_chart(
        rsi_chart,
        use_container_width=True
    )

    # ---------------------------------
    # 16. PAPER TRADING CALCULATOR
    # ---------------------------------

    st.divider()

    st.subheader("💰 Paper Trading Calculator")

    st.write(
        f"Available Virtual Capital: ₹{capital:,.2f}"
    )

    col1, col2 = st.columns(2)

    with col1:

        entry = st.number_input(
            "Entry Price",
            min_value=0.0,
            value=float(latest["Close"]),
            format="%.4f"
        )

        quantity = st.number_input(
            "Quantity",
            min_value=0.0,
            value=0.01,
            format="%.6f"
        )

    with col2:

        stop_loss = st.number_input(
            "Stop Loss",
            min_value=0.0,
            value=float(latest["Close"] * 0.98),
            format="%.4f"
        )

        target = st.number_input(
            "Target Price",
            min_value=0.0,
            value=float(latest["Close"] * 1.04),
            format="%.4f"
        )

    if st.button("Calculate Paper Trade"):

        investment = entry * quantity
        risk = (entry - stop_loss) * quantity
        reward = (target - entry) * quantity

        st.write(f"Investment: {investment:.4f} USDT")
        st.write(f"Potential Profit: {reward:.4f} USDT")
        st.write(f"Potential Loss: {risk:.4f} USDT")

        if investment > capital:
            st.error("Trade value exceeds virtual capital.")
        elif stop_loss >= entry or target <= entry:
            st.warning("Check Stop Loss and Target values.")
        else:
            st.success("Paper trade calculation completed.")

    # ---------------------------------
    # 17. RECENT MARKET DATA
    # ---------------------------------

    with st.expander("View Recent Candle Data"):

        st.dataframe(
            df.tail(20).sort_values(
                "Timestamp",
                ascending=False
            ),
            use_container_width=True
        )

    st.caption(
        "Last candle timestamp: "
        + str(latest["Timestamp"])
    )

except requests.exceptions.RequestException as error:

    st.error("Mudrex API connection failed.")
    st.caption(str(error))

except Exception as error:

    st.error("Dashboard error.")
    st.caption(str(error))


# ---------------------------------
# 18. FOOTER
# ---------------------------------

st.divider()

st.caption(
    "AI Trading Assistant | Demo Version | "
    "No real orders | Use at your own risk"
)



