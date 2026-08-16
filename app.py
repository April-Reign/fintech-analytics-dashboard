import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================
# PAGE SETUP
# ==========================

st.set_page_config(
    page_title="Fintech Analytics Dashboard",
    page_icon="💳",
    layout="wide"
)

st.title("💳 Fintech Analytics Dashboard")

st.markdown("""
Analyze transaction activity, customer behavior, fraud trends, and geographic spending patterns using interactive filters and visualizations.
""")



# ==========================
# LOAD DATA
# ==========================

df = pd.read_csv("data/transactions.csv")
customersDf = pd.read_csv("data/customers.csv")

df["timestamp"] = pd.to_datetime(df["timestamp"])
df["month"] = df["timestamp"].dt.month_name()

# Add customer information such as plan and age group
df = df.merge(
    customersDf,
    on="customer_id",
    how="left"
)

# ==========================
# SIDEBAR FILTERS
# ==========================

st.sidebar.header("Filters")

selectedCountries = st.sidebar.multiselect(
    "Customer Country",
    options=sorted(df["customer_country"].unique()),
    default=sorted(df["customer_country"].unique())
)

selectedTypes = st.sidebar.multiselect(
    "Transaction Type",
    options=sorted(df["transaction_type"].unique()),
    default=sorted(df["transaction_type"].unique())
)

selectedStatuses = st.sidebar.multiselect(
    "Transaction Status",
    options=sorted(df["status"].unique()),
    default=sorted(df["status"].unique())
)

minDate = df["timestamp"].dt.date.min()
maxDate = df["timestamp"].dt.date.max()

selectedDates = st.sidebar.date_input(
    "Date Range",
    value=(minDate, maxDate),
    min_value=minDate,
    max_value=maxDate
)

selectedPlans = st.sidebar.multiselect(
    "Customer Plan",
    options=sorted(df["plan"].dropna().unique()),
    default=sorted(df["plan"].dropna().unique())
)

selectedAgeBands = st.sidebar.multiselect(
    "Age Group",
    options=sorted(df["age_band"].dropna().unique()),
    default=sorted(df["age_band"].dropna().unique())
)

startDate, endDate = selectedDates

selectedCurrency = st.sidebar.selectbox(
    "Currency",
    options=sorted(df["currency"].unique())
)

# ==========================
# FILTER DATA
# ==========================

filteredDf = df[
    (df["customer_country"].isin(selectedCountries))
    &
    (df["transaction_type"].isin(selectedTypes))
    &
    (df["status"].isin(selectedStatuses))
    &
    (df["timestamp"].dt.date >= startDate)
    &
    (df["timestamp"].dt.date <= endDate)
        &
    (df["plan"].isin(selectedPlans))
    &
    (df["age_band"].isin(selectedAgeBands))
    &
    (df["currency"] == selectedCurrency)
].copy()

if filteredDf.empty:
    st.warning("No transactions match the selected filters. Try changing your filter selections.")
    st.stop()

# ==========================
# KPI CALCULATIONS
# ==========================

totalTransactions = len(filteredDf)
totalAmount = filteredDf["amount"].sum()
averageTransaction = filteredDf["amount"].mean()

fraudTransactions = len(
    filteredDf[filteredDf["is_fraud"] == "Yes"]
)

fraudRate = (
    fraudTransactions / totalTransactions * 100
    if totalTransactions > 0
    else 0
)

currencySymbols = {
    "GBP": "£",
    "EUR": "€",
    "PLN": "zł"
}

currencySymbol = currencySymbols.get(
    selectedCurrency,
    selectedCurrency + " "
)

def formatMoney(value):

    if value >= 1_000_000:
        return f"{currencySymbol}{value/1_000_000:.2f}M"

    elif value >= 1_000:
        return f"{currencySymbol}{value/1_000:.1f}K"

    return f"{currencySymbol}{value:,.2f}"

overviewTab, customersTab, fraudTab, geographyTab, transactionsTab = st.tabs(
    [
    "📊 Overview",
    "👥 Customers",
    "⚠️ Fraud Analysis",
    "🌍 Geography",
    "💳 Transactions"
]
)

with overviewTab:
        
    # ==========================
    # KPI CARDS
    # ==========================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Transactions",
        f"{totalTransactions:,}"
    )

    col2.metric(
        "💰 Total Transaction Value",
        formatMoney(totalAmount)
    )

    col3.metric(
        "💳 Average Transaction",
        formatMoney(averageTransaction)
    )

    col4.metric(
        "⚠️ Fraud Rate",
        f"{fraudRate:.2f}%"
    )
    # ==========================
    # DASHBOARD SUMMARY
    # ==========================

    st.subheader("📋 Dashboard Summary")

    summaryCategoryTotals = (
        filteredDf.groupby("merchant_category")["amount"]
        .sum()
    )

    summaryMerchantTotals = (
        filteredDf.groupby("merchant_name")["amount"]
        .sum()
    )

    topCategory = summaryCategoryTotals.idxmax()
    topCategoryAmount = summaryCategoryTotals.max()

    topMerchant = summaryMerchantTotals.idxmax()
    topMerchantAmount = summaryMerchantTotals.max()

    st.markdown(
        f"""
        - **Top spending category:** {topCategory} ({formatMoney(topCategoryAmount)})
        - **Top merchant:** {topMerchant} ({formatMoney(topMerchantAmount)})
        - **Fraud rate:** {fraudRate:.2f}%
        - **Average transaction:** {formatMoney(averageTransaction)}
        """
    )
    # ==========================
    # SPENDING BY CATEGORY
    # ==========================

    st.subheader("Spending by Category")

    categoryTotals = (
        filteredDf.groupby("merchant_category")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    categoryFig = px.bar(
        categoryTotals,
        x="merchant_category",
        y="amount",
        color="amount",
        color_continuous_scale="Greens",
        labels={
            "merchant_category": "Merchant Category",
            "amount": f"Total Amount ({selectedCurrency})"
        }
    )

    st.plotly_chart(
        categoryFig,
        width="stretch"
    )


    # ==========================
    # MONTHLY TRANSACTION VOLUME
    # ==========================

    st.subheader("Monthly Transaction Value")

    filteredDf["month_number"] = filteredDf["timestamp"].dt.month

    monthlyTotals = (
        filteredDf.groupby(["month_number", "month"])["amount"]
        .sum()
        .reset_index()
        .sort_values("month_number")
    )

    monthlyFig = px.line(
        monthlyTotals,
        x="month",
        y="amount",
        markers=True,
        labels={
            "month": "Month",
            "amount": f"Total Amount ({selectedCurrency})"
        }
    )

    monthlyFig.update_traces(
        line_color="darkgreen",
        marker_color="darkgreen"
    )

    st.plotly_chart(
        monthlyFig,
        width="stretch"
    )

with customersTab:
    # ==========================
    # ROW 1 - MERCHANTS & CUSTOMERS
    # ==========================

    leftCol, rightCol = st.columns(2)

    with leftCol:

        st.subheader("Top 10 Merchants")

        topMerchants = (
            filteredDf.groupby("merchant_name")["amount"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        topMerchantsDf = (
            topMerchants
            .reset_index()
            .sort_values("amount")
        )

        merchantFig = px.bar(
            topMerchantsDf,
            x="amount",
            y="merchant_name",
            orientation="h"
        )

        merchantFig.update_traces(
            marker_color="darkgreen"
        )

        st.plotly_chart(
            merchantFig,
            width="stretch"
        )

    with rightCol:

        st.subheader("Top 10 Customers")

        topCustomers = (
            filteredDf.groupby("customer_id")["amount"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        topCustomersDf = (
            topCustomers
            .reset_index()
            .sort_values("amount")
        )

        customerFig = px.bar(
            topCustomersDf,
            x="amount",
            y="customer_id",
            orientation="h"
        )

        customerFig.update_traces(
            marker_color="darkgreen"
        )

        st.plotly_chart(
            customerFig,
            width="stretch"
        )


    # ==========================
    # ROW 2 - PLAN & AGE GROUP
    # ==========================

    leftCol2, rightCol2 = st.columns(2)

    with leftCol2:

        st.subheader("Transaction Value by Customer Plan")

        planTotals = (
            filteredDf.groupby("plan")["amount"]
            .sum()
            .reset_index()
            .sort_values("amount", ascending=False)
        )

        planFig = px.bar(
            planTotals,
            x="plan",
            y="amount"
        )

        planFig.update_traces(
            marker_color="darkgreen"
        )

        st.plotly_chart(
            planFig,
            width="stretch"
        )

    with rightCol2:

        st.subheader("Transaction Value by Age Group")

        ageTotals = (
            filteredDf.groupby("age_band")["amount"]
            .sum()
            .reset_index()
            .sort_values("amount", ascending=False)
        )

        ageFig = px.bar(
            ageTotals,
            x="age_band",
            y="amount"
        )

        ageFig.update_traces(
            marker_color="darkgreen"
        )

        st.plotly_chart(
            ageFig,
            width="stretch"
        )

with fraudTab:

    # ==========================
    # FRAUD KPIs
    # ==========================

    st.subheader("⚠️ Fraud Overview")

    fraudDf = filteredDf[
        filteredDf["is_fraud"] == "Yes"
    ].copy()

    fraudCount = len(fraudDf)

    fraudAmount = fraudDf["amount"].sum()

    fraudAverage = (
        fraudDf["amount"].mean()
        if fraudCount > 0
        else 0
    )

    fraudCol1, fraudCol2, fraudCol3 = st.columns(3)

    fraudCol1.metric(
        "Fraud Transactions",
        f"{fraudCount:,}"
    )

    fraudCol2.metric(
        "Fraud Transaction Volume",
        formatMoney(fraudAmount)
    )

    fraudCol3.metric(
        "Average Fraud Transaction",
        formatMoney(fraudAverage)
    )


    # ==========================
    # FRAUD BY TRANSACTION TYPE
    # ==========================

    st.subheader("Fraud by Transaction Type")

    fraudByType = (
        fraudDf.groupby("transaction_type")
        .size()
        .reset_index(name="fraud_count")
        .sort_values("fraud_count", ascending=False)
    )

    if not fraudByType.empty:

        fraudTypeFig = px.bar(
            fraudByType,
            x="transaction_type",
            y="fraud_count",
            labels={
                "transaction_type": "Transaction Type",
                "fraud_count": "Fraud Transactions"
            }
        )

        fraudTypeFig.update_traces(
            marker_color="darkred"
        )

        st.plotly_chart(
            fraudTypeFig,
            width="stretch"
        )


    # ==========================
    # FRAUD BY COUNTRY
    # ==========================

    st.subheader("Fraud by Transaction Country")

    fraudByCountry = (
        fraudDf.groupby("transaction_country")
        .size()
        .reset_index(name="fraud_count")
        .sort_values("fraud_count", ascending=False)
    )

    if not fraudByCountry.empty:

        fraudCountryFig = px.bar(
            fraudByCountry,
            x="transaction_country",
            y="fraud_count",
            labels={
                "transaction_country": "Country",
                "fraud_count": "Fraud Transactions"
            }
        )

        fraudCountryFig.update_traces(
            marker_color="darkred"
        )

        st.plotly_chart(
            fraudCountryFig,
            width="stretch"
        )


    # ==========================
    # LARGEST FRAUD TRANSACTIONS
    # ==========================

    st.subheader("Largest Fraud Transactions")

    largestFraud = (
        fraudDf.sort_values(
            "amount",
            ascending=False
        )
        .head(10)
    )

    fraudDisplayColumns = [
        "timestamp",
        "customer_id",
        "transaction_type",
        "merchant_name",
        "amount",
        "currency",
        "transaction_country",
        "status"
    ]

    fraudDisplayDf = largestFraud[fraudDisplayColumns].copy()

    fraudDisplayDf["amount"] = fraudDisplayDf["amount"].apply(formatMoney)

    st.dataframe(
        fraudDisplayDf,
        width="stretch",
        hide_index=True
    )

with geographyTab:

    # ==========================
    # TRANSACTION VOLUME BY COUNTRY
    # ==========================

    st.subheader("🌍 Transaction Volume by Country")

    countryTotals = (
        filteredDf.groupby("transaction_country")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    countryFig = px.bar(
        countryTotals,
        x="transaction_country",
        y="amount",
        labels={
            "transaction_country": "Country",
            "amount": f"Total Amount ({selectedCurrency})"
        }
    )

    countryFig.update_traces(
        marker_color="darkgreen"
    )

    st.plotly_chart(
        countryFig,
        width="stretch"
    )


    # ==========================
    # CUSTOMER COUNTRY
    # ==========================

    st.subheader("Active Customers by Country")

    customerCountries = (
        filteredDf.groupby("customer_country")["customer_id"]
        .nunique()
        .reset_index(name="customers")
        .sort_values("customers", ascending=False)
    )

    customerCountryFig = px.bar(
        customerCountries,
        x="customer_country",
        y="customers",
        labels={
            "customer_country": "Country",
            "customers": "Unique Customers"
        }
    )

    customerCountryFig.update_traces(
        marker_color="darkgreen"
    )

    st.plotly_chart(
        customerCountryFig,
        width="stretch"
    )

with transactionsTab:

    # ==========================
    # TRANSACTION TABLE
    # ==========================

    st.subheader("Transaction Details")

    displayColumns = [
        "timestamp",
        "customer_id",
        "transaction_type",
        "merchant_category",
        "merchant_name",
        "amount",
        "currency",
        "customer_country",
        "transaction_country",
        "status",
        "is_fraud"
    ]

    displayDf = filteredDf[displayColumns].copy()

    displayDf["amount"] = displayDf["amount"].apply(formatMoney)

    st.dataframe(
        displayDf,
        width="stretch",
        hide_index=True
    )


    # ==========================
    # DOWNLOAD FILTERED DATA
    # ==========================

    st.subheader("Download Data")

    csv = filteredDf.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Filtered Transactions",
        data=csv,
        file_name="filtered_transactions.csv",
        mime="text/csv"
    )