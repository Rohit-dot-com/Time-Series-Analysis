import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import datetime
import ta
from pages.utils.plotly_figure import plotly_table

# set page configuration
st.set_page_config(
    page_title = "Stock Analysis",
    page_icon = "page_with_curl",
    layout = "wide"
)

st.title("Stock Analysis")

col1,col2,col3 = st.columns(3)

today=datetime.date.today()

with col1:
    ticker = st.text_input("Stock Ticker", "TSLA")
with col2:
    start_date = st.date_input("Choose Start Date", datetime.date(today.year-1,today.month,today.day))
with col3:
    end_date = st.date_input("Choose End Date", datetime.date(today.year-1,today.month,today.day))

st.subheader(ticker)

stock = yf.Ticker(ticker)

# Fetch company information
info = stock.info

# Display company details
st.write(info.get('longBusinessSummary', 'Company description not available'))

st.write("**Sector:**", info.get('sector', 'Not available'))

st.write("**Full Time Employees:**", info.get('fullTimeEmployees', 'Not available'))

st.write("**Website:**", info.get('website', 'Not available'))

col1, col2 = st.columns(2)

with col1:
    df = pd.DataFrame(index = ['Market Cap','Beta', 'EPS', 'P/E Ratio'])
    df[''] = [info.get("marketCap"), info.get("beta"), info.get("trailingEps"), info.get("trailingPE")]
    fig_df = plotly_table(df)
    st.plotly_chart(fig_df, use_container_width=True)

with col2:
    df = pd.DataFrame(index = ['Quick Ratio','Revenue per Share', 'Profit Margin', 'Debt to Equity', 'Return on Equity'])
    df[''] = [info.get("quickRatio"), info.get("revenuePerShare"), info.get("profitMargins"), info.get("debtToEquity"), info.get("returnOnEquity")]
    fig_df = plotly_table(df)
    st.plotly_chart(fig_df, use_container_width=True) 

data = yf.download(
    ticker,
    start=start_date,
    end=end_date,
    progress=False
)

# Check whether stock data is available
if data.empty:
    st.error("No stock data available. Please check the ticker symbol and date range.")
    st.stop()

# Handle MultiIndex columns returned by newer yfinance versions
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

# Display stock data
st.write(data)
st.write("Number of rows:", len(data))

# Extract closing prices
close_prices = data['Close'].dropna()

# Check whether at least two closing prices are available
if len(close_prices) < 2:
    st.warning("Not enough stock data to calculate daily change.")
    st.stop()

# Calculate daily change
latest_close = close_prices.iloc[-1]
previous_close = close_prices.iloc[-2]

daily_change = latest_close - previous_close

# Display metrics
col1, col2, col3 = st.columns(3)

col1.metric(
    "Latest Closing Price",
    round(latest_close, 2),
    round(daily_change, 2)
)

col2.metric(
    "Previous Closing Price",
    round(previous_close, 2)
)

col3.metric(
    "Daily Change (%)",
    f"{(daily_change / previous_close) * 100:.2f}%"
)
