
import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf

st.set_page_config(
    page_title="Wallstems Market AI",
    page_icon="📊",
    layout="wide"
)

st.title("WALLSTEMS MARKET AI")
st.caption("Educational Market Analysis Dashboard")

st.divider()

markets = {
    "XAUUSD": "GC=F",
    "BTCUSD": "BTC-USD",
    "USDJPY": "JPY=X"
}

for name, ticker in markets.items():
    st.subheader(name)

    try:
        data = yf.download(
            ticker,
            period="1mo",
            interval="1h",
            progress=False
        )

        if data.empty:
            st.warning("Market data is currently unavailable.")
            continue

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        close = data["Close"].dropna()

        if close.empty:
            st.warning("No usable price data found.")
            continue

        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.rolling(14).mean()
        avg_loss = loss.rolling(14).mean()
        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        latest_rsi = float(rsi.iloc[-1])
        price = float(close.iloc[-1])
        ema20 = float(close.ewm(span=20).mean().iloc[-1])
        ema50 = float(close.ewm(span=50).mean().iloc[-1])
        close_4h = close.resample("4h").last().dropna()
        close_daily = close.resample("1D").last().dropna()

        ema20_4h = close_4h.ewm(span=20).mean().iloc[-1]
        ema50_4h = close_4h.ewm(span=50).mean().iloc[-1]

        ema20_daily = close_daily.ewm(span=20).mean().iloc[-1]
        ema50_daily = close_daily.ewm(span=50).mean().iloc[-1]

        trend_4h = "BULLISH" if ema20_4h > ema50_4h else "BEARISH"
        trend_daily = "BULLISH" if ema20_daily > ema50_daily else "BEARISH"
        direction = (
            "BULLISH" if ema20 > ema50
            else "BEARISH" if ema20 < ema50
            else "MIXED"
        )
        highs = data["High"].dropna()
        lows = data["Low"].dropna()
        recent_resistance = float(highs.tail(20).max())
        recent_support = float(lows.tail(20).min())
        swing_highs = highs[
        (highs.shift(1) < highs) &
        (highs.shift(-1) < highs)
        ]

        swing_lows = lows[
        (lows.shift(1) > lows) &
        (lows.shift(-1) > lows)
        ]

        if len(swing_highs) >= 2:
            previous_high = swing_highs.iloc[-2]
            latest_high = swing_highs.iloc[-1]

            high_structure = (
        "HH" if latest_high > previous_high
        else "LH" if latest_high < previous_high
        else "Equal High"
        )
        else:
            high_structure = "Insufficient data"

        if len(swing_lows) >= 2:
           previous_low = swing_lows.iloc[-2]
           latest_low = swing_lows.iloc[-1]

           low_structure = (
               "HL" if latest_low > previous_low
               else "LL" if latest_low < previous_low
               else "Equal Low"
            )
        else:
            low_structure = "Insufficient data"
        col1.metric("Latest available price", round(price, 5))
        col2.metric("EMA 20", round(ema20, 5))
        col3.metric("EMA 50", round(ema50, 5))
        st.metric("RSI (14)", round(latest_rsi, 2))
        st.write("1H direction:", direction)
        st.write("4H direction:", trend_4h)
        st.write("DAILY direction:", trend_daily)
        st.write("Market Structure High:", high_structure)
        st.write("Market Structure Low:", low_structure)
        st.write("Estimated Resistance:", round(recent_resistance, 5))
        st.write("Estimated Support:", round(recent_support, 5))
        st.caption("Data source: Yahoo Finance. Prices may differ from broker feeds.")
        timeframe = st.selectbox(
        "Select chart timeframe",
        ["1H", "4H", "Daily"],
        key=f"{name}_timeframe"
        )

        if timeframe == "1H":
            chart_data = close
        elif timeframe == "4H":
            chart_data = close_4h
        else:
            chart_data = close_daily

        st.line_chart(chart_data.tail(100))

    except Exception as error:
        st.error(f"Could not load {name}: {error}")

    st.divider()

st.caption("Wallstems Market AI | Version 1.0")
