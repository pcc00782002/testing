import streamlit as st
import yfinance as yf
import pandas_ta as ta
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="投資選股 Dashboard", layout="wide")
st.title("📈 美股 + Crypto 技術分析 Dashboard")

tickers = ["AAPL", "TSLA", "BTC-USD", "ETH-USD", "NVDA", "MSFT"]
selected_ticker = st.sidebar.selectbox("選擇標的", tickers, index=0)

@st.cache_data(ttl=1800)
def get_data(ticker):
    df = yf.download(ticker, period="6mo", interval="1d", progress=False, auto_adjust=True)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    df.ta.macd(append=True)
    df.ta.rsi(append=True)
    df.ta.sma(length=20, append=True)
    df.ta.sma(length=50, append=True)
    return df

df = get_data(selected_ticker)
latest = df.iloc[-1]

signal = "觀望"
if latest['RSI_14'] < 40 and latest['Close'] > latest['SMA_20']:
    signal = "潛在買入"
elif latest['MACD_12_26_9'] > latest['MACDs_12_26_9'] and latest['RSI_14'] > 55:
    signal = "技術面偏多"
elif latest['RSI_14'] > 70:
    signal = "注意超買"

col1, col2, col3, col4 = st.columns(4)
col1.metric("最新價格", f"{latest['Close']:.2f}")
col2.metric("RSI (14)", f"{latest['RSI_14']:.1f}")
col3.metric("MACD", f"{latest['MACD_12_26_9']:.2f}")
col4.metric("建議", signal)

st.divider()

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.7, 0.3])

fig.add_trace(go.Candlestick(
    x=df.index, open=df['Open'], high=df['High'],
    low=df['Low'], close=df['Close'], name="K線"
), row=1, col=1)

fig.add_trace(go.Scatter(x=df.index, y=df['SMA_20'], name="SMA 20", line=dict(color='orange', width=2)), row=1, col=1)
fig.add_trace(go.Scatter(x=df.index, y=df['SMA_50'], name="SMA 50", line=dict(color='blue', width=2)), row=1, col=1)

fig.add_trace(go.Scatter(x=df.index, y=df['RSI_14'], name="RSI"), row=2, col=1)
fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)

fig.update_layout(height=700, hovermode="x unified", xaxis_rangeslider_visible=False)
st.plotly_chart(fig, use_container_width=True)

st.caption("資料來源：Yahoo Finance | 僅供參考，非投資建議")
