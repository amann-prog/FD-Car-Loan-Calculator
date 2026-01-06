"""
Car + FD EMI Planner
-------------------
A web-based financial planner built using Streamlit.

Purpose:
- Use FD-backed loan + small car loan
- Use FD monthly payout to offset car EMI
- Show REAL net monthly cash outflow
- Allow full comparison across car prices

Tech:
- Python only (no JS)
- Streamlit for clean web UI
"""

# -----------------------------
# Imports
# -----------------------------
import streamlit as st
import pandas as pd
from math import pow

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Car + FD EMI Planner",
    layout="centered"
)

# -----------------------------
# Title Section
# -----------------------------
st.title("🚗 Car + FD EMI Planner")
st.caption(
    "Plan a car purchase using FD-backed loan strategy "
    "and minimize monthly EMI stress."
)

st.divider()

# -----------------------------
# Core Financial Logic
# -----------------------------

def calculate_emi(principal, annual_rate, years):
    """
    Calculate EMI using standard loan formula.

    principal   : Loan amount
    annual_rate : Interest rate per year (%)
    years       : Loan tenure in years
    """
    r = annual_rate / 12 / 100
    n = years * 12

    if r == 0:
        return principal / n

    return principal * r * pow(1 + r, n) / (pow(1 + r, n) - 1)

# -----------------------------
# INPUT SECTION
# -----------------------------
st.subheader("🔢 Inputs")

col1, col2 = st.columns(2)

# FD-related inputs
with col1:
    fd_amount = st.number_input(
        "FD Amount (₹)",
        min_value=0,
        value=400000,
        step=50000
    )

    fd_interest = st.number_input(
        "FD Interest (%)",
        min_value=0.0,
        value=6.0,
        step=0.1
    )

    fd_loan_percent = st.number_input(
        "Loan on FD (%)",
        min_value=0.0,
        max_value=100.0,
        value=80.0,
        step=5.0
    )

# Car-loan-related inputs
with col2:
    car_interest = st.number_input(
        "Car Loan Interest (%)",
        min_value=0.0,
        value=9.5,
        step=0.1
    )

    car_years = st.number_input(
        "Car Loan Tenure (Years)",
        min_value=1,
        value=5,
        step=1
    )

    tax_rate = st.number_input(
        "Tax on FD Interest (%)",
        min_value=0.0,
        max_value=30.0,
        value=20.0,
        step=5.0
    )

# -----------------------------
# DERIVED FD VALUES
# -----------------------------
# Monthly FD interest payout (gross and net)
fd_monthly_gross = (fd_amount * fd_interest / 100) / 12
fd_monthly_net = fd_monthly_gross * (1 - tax_rate / 100)

# Loan amount available against FD
fd_loan_amount = fd_amount * fd_loan_percent / 100

# -----------------------------
# SINGLE CAR SCENARIO
# -----------------------------
st.divider()
st.subheader("🚘 Single Car Scenario")

car_price = st.number_input(
    "Car Price (₹)",
    min_value=0,
    value=500000,
    step=50000
)

# Car loan required after using FD loan
car_loan_amount = max(0, car_price - fd_loan_amount)

# EMI calculation
car_emi = calculate_emi(
    car_loan_amount,
    car_interest,
    car_years
)

# Net monthly burden after FD payout offset
net_monthly_outflow = car_emi - fd_monthly_net

# -----------------------------
# RESULT DISPLAY
# -----------------------------
colA, colB = st.columns(2)

with colA:
    st.metric("FD Monthly Payout (Net)", f"₹{fd_monthly_net:,.0f}")
    st.metric("FD Loan Used", f"₹{fd_loan_amount:,.0f}")
    st.metric("Car Loan Amount", f"₹{car_loan_amount:,.0f}")

with colB:
    st.metric("Car EMI", f"₹{car_emi:,.0f}")
    st.metric("Net Monthly Outflow", f"₹{net_monthly_outflow:,.0f}")

# EMI target indicator
if net_monthly_outflow <= 2000:
    st.success("✅ EMI target achieved (≤ ₹2,000/month)")
else:
    st.warning("⚠️ EMI exceeds ₹2,000/month target")

# -----------------------------
# COMPARISON TABLE SECTION
# -----------------------------
st.divider()
st.subheader("📊 Comparison Table")

# Price range controls
price_start = st.number_input(
    "Start Car Price (₹)",
    value=500000,
    step=50000
)

price_end = st.number_input(
    "End Car Price (₹)",
    value=1500000,
    step=50000
)

price_step = st.number_input(
    "Step (₹)",
    value=30000,
    step=10000
)

# Generate table data
rows = []
price = price_start

while price <= price_end:
    loan_needed = max(0, price - fd_loan_amount)
    emi = calculate_emi(loan_needed, car_interest, car_years)
    net = emi - fd_monthly_net

    rows.append({
        "Car Price (₹ Lakh)": round(price / 100000, 2),
        "FD Loan Used (₹ Lakh)": round(fd_loan_amount / 100000, 2),
        "Car Loan (₹ Lakh)": round(loan_needed / 100000, 2),
        "Car EMI (₹)": round(emi),
        "Net Monthly Outflow (₹)": round(net)
    })

    price += price_step

# Create DataFrame
df = pd.DataFrame(rows)

# Display table
st.dataframe(df, use_container_width=True)

# -----------------------------
# END OF APP
# -----------------------------
