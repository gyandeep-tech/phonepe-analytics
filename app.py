import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="PhonePe Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 PhonePe Analytics Dashboard")
st.markdown("Interactive dashboard for analyzing PhonePe transaction, user, and insurance data.")

# ================= LOAD DATA =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "csv_files")

@st.cache_data
def load_data():
    df_trans = pd.read_csv(os.path.join(DATA_DIR, "aggregated_transaction.csv"))
    df_user = pd.read_csv(os.path.join(DATA_DIR, "aggregated_user.csv"))
    df_ins = pd.read_csv(os.path.join(DATA_DIR, "aggregated_insurance.csv"))

    return df_trans, df_user, df_ins

with st.spinner("Loading datasets..."):
    df_trans, df_user, df_ins = load_data()

# ================= SIDEBAR =================
st.sidebar.title("🔍 Filters")

state = st.sidebar.selectbox(
    "Select State",
    sorted(df_trans["state"].unique())
)

year = st.sidebar.selectbox(
    "Select Year",
    sorted(df_trans["year"].unique())
)

quarter = st.sidebar.selectbox(
    "Select Quarter",
    sorted(df_trans["quarter"].unique())
)

section = st.sidebar.radio(
    "Navigate",
    ["Transactions", "Users", "Insurance"]
)

# ================= FILTER DATA =================
filtered_trans = df_trans[
    (df_trans["state"] == state) &
    (df_trans["year"] == year) &
    (df_trans["quarter"] == quarter)
]

filtered_user = df_user[
    (df_user["state"] == state) &
    (df_user["year"] == year) &
    (df_user["quarter"] == quarter)
]

filtered_ins = df_ins[
    (df_ins["state"] == state) &
    (df_ins["year"] == year) &
    (df_ins["quarter"] == quarter)
]

# ================= KPI CARDS =================
st.subheader("📌 Key Performance Indicators")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "💰 Total Transactions",
        f"{filtered_trans['transaction_amount'].sum():,.0f}"
    )

with col2:
    st.metric(
        "👥 Registered Users",
        f"{filtered_user['registered_users'].sum():,.0f}"
    )

with col3:
    st.metric(
        "🛡 Insurance Amount",
        f"{filtered_ins['insurance_amount'].sum():,.0f}"
    )

st.markdown("---")

# ================= TRANSACTION SECTION =================
if section == "Transactions":

    st.header("💰 Transaction Analysis")

    # Year-wise trend
    year_data = df_trans.groupby("year")["transaction_amount"].sum().reset_index()

    fig = px.line(
        year_data,
        x="year",
        y="transaction_amount",
        markers=True,
        title="Year-wise Transaction Growth"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Transaction type analysis
    type_data = filtered_trans.groupby(
        "transaction_type"
    )["transaction_amount"].sum().reset_index()

    fig = px.bar(
        type_data,
        x="transaction_type",
        y="transaction_amount",
        title="Transaction Type Analysis",
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

    # Top / Bottom states
    view = st.radio(
        "Select View",
        ["Top States", "Bottom States"],
        horizontal=True
    )

    state_data = df_trans.groupby(
        "state"
    )["transaction_amount"].sum().reset_index()

    if view == "Top States":
        state_data = state_data.sort_values(
            by="transaction_amount",
            ascending=False
        ).head(10)
    else:
        state_data = state_data.sort_values(
            by="transaction_amount",
            ascending=True
        ).head(10)

    fig = px.bar(
        state_data,
        x="state",
        y="transaction_amount",
        title=view,
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("📌 Insight: Digital transactions are concentrated in a few major states.")

    st.download_button(
        "⬇ Download Transaction Data",
        data=filtered_trans.to_csv(index=False),
        file_name="transactions.csv",
        mime="text/csv"
    )

# ================= USER SECTION =================
elif section == "Users":

    st.header("👥 User Analysis")

    # User growth
    user_growth = df_user.groupby(
        "year"
    )["registered_users"].sum().reset_index()

    fig = px.line(
        user_growth,
        x="year",
        y="registered_users",
        markers=True,
        title="Registered User Growth"
    )

    st.plotly_chart(fig, use_container_width=True)

    # App opens trend
    app_opens = df_user.groupby(
        "year"
    )["app_opens"].sum().reset_index()

    fig = px.line(
        app_opens,
        x="year",
        y="app_opens",
        markers=True,
        title="App Opens Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Engagement ratio
    engagement = df_user.groupby("state").agg({
        "registered_users": "sum",
        "app_opens": "sum"
    }).reset_index()

    engagement["engagement_ratio"] = (
        engagement["app_opens"] /
        engagement["registered_users"]
    )

    top_engagement = engagement.sort_values(
        by="engagement_ratio",
        ascending=False
    ).head(10)

    fig = px.bar(
        top_engagement,
        x="state",
        y="engagement_ratio",
        title="Top Engagement States",
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("📌 Insight: Some states show very high engagement despite fewer users.")

    st.download_button(
        "⬇ Download User Data",
        data=filtered_user.to_csv(index=False),
        file_name="users.csv",
        mime="text/csv"
    )

# ================= INSURANCE SECTION =================
elif section == "Insurance":

    st.header("🛡 Insurance Analysis")

    # Insurance growth
    insurance_growth = df_ins.groupby(
        "year"
    )["insurance_amount"].sum().reset_index()

    fig = px.line(
        insurance_growth,
        x="year",
        y="insurance_amount",
        markers=True,
        title="Insurance Growth"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Insurance type distribution
    insurance_type = filtered_ins.groupby(
        "insurance_type"
    )["insurance_amount"].sum().reset_index()

    fig = px.pie(
        insurance_type,
        names="insurance_type",
        values="insurance_amount",
        title="Insurance Type Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Top states
    top_states = df_ins.groupby(
        "state"
    )["insurance_amount"].sum().reset_index()

    top_states = top_states.sort_values(
        by="insurance_amount",
        ascending=False
    ).head(10)

    fig = px.bar(
        top_states,
        x="state",
        y="insurance_amount",
        title="Top Insurance States",
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("📌 Insight: Insurance adoption is increasing steadily across states.")

    st.download_button(
        "⬇ Download Insurance Data",
        data=filtered_ins.to_csv(index=False),
        file_name="insurance.csv",
        mime="text/csv"
    )

# ================= RAW DATA =================
st.markdown("---")

with st.expander("📄 View Raw Data"):
    if section == "Transactions":
        st.dataframe(filtered_trans)

    elif section == "Users":
        st.dataframe(filtered_user)

    else:
        st.dataframe(filtered_ins)

# ================= FOOTER =================
st.markdown("---")
st.markdown(
    "<center>🚀 Built with Streamlit by GYAN | PhonePe Analytics Project</center>",
    unsafe_allow_html=True
)