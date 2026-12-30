
try:
    result = get_market_data()

    st.write("API Response Preview:")
    st.json(result)

    # Mudrex response structure
    market = result.get("data", result)

    if isinstance(market, dict):
        rows = []

        for symbol in ["btc/usdt", "eth/usdt", "sol/usdt"]:
            candles = market.get(symbol, [])

            if candles:
                latest = candles[-1]

                rows.append({
                    "Asset": symbol.upper(),
                    "Open": float(latest[1]),
                    "High": float(latest[2]),
                    "Low": float(latest[3]),
                    "Close (USDT)": float(latest[4]),
                    "Volume": float(latest[5])
                })

        if rows:
            st.success("Market Data Loaded!")
            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True
            )
        else:
            st.warning(
                "No supported symbol data found. "
                "Check API Response Preview above."
            )
    else:
        st.error("Unexpected API response format.")

except Exception as error:
    st.error(f"API Error: {error}")

