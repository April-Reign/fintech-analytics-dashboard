# ==========================
# IMPORTS
# ==========================

import pandas as pd
import matplotlib.pyplot as plt


# ==========================
# LOAD DATA
# ==========================

df = pd.read_csv("data/transactions.csv")

customersDf = pd.read_csv("data/customers.csv")


# ==========================
# DATA PREPARATION
# ==========================

# Convert timestamp from text into a real datetime value
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Create a new month column from the timestamp
df["month"] = df["timestamp"].dt.month_name()

df["month_number"] = df["timestamp"].dt.month

df = df.merge(
    customersDf,
    on="customer_id",
    how="left"
)

# ==========================
# CURRENCY FILTER
# ==========================

analysisCurrency = "EUR"

df = df[
    df["currency"] == analysisCurrency
].copy()

# ==========================
# DATA INSPECTION
# ==========================

print("\n========== FIRST 5 ROWS ==========")
print(df.head())

print("\n========== COLUMNS ==========")
print(df.columns)

print("\n========== DATASET INFO ==========")
df.info()

print("\n========== MISSING VALUES ==========")
print(df.isna().sum())


# ==========================
# KPIs
# ==========================

print("\n========== KPIs ==========")

print(f"Total transactions: {len(df):,}")
print(f"Total transaction amount ({analysisCurrency}): {df['amount'].sum():,.2f}")
print(f"Average transaction ({analysisCurrency}): {df['amount'].mean():,.2f}")
print(f"Largest transaction ({analysisCurrency}): {df['amount'].max():,.2f}")
print(f"Smallest transaction ({analysisCurrency}): {df['amount'].min():,.2f}")


# ==========================
# TRANSACTION ANALYSIS
# ==========================

print("\n========== TRANSACTION TYPES ==========")
print(df["transaction_type"].value_counts())

print("\n========== TRANSACTION STATUS ==========")
print(df["status"].value_counts())

print("\n========== FRAUD ==========")
print(df["is_fraud"].value_counts())


# ==========================
# CATEGORY ANALYSIS
# ==========================

print("\n========== SPENDING BY CATEGORY ==========")

categoryTotals = (
    df.groupby("merchant_category")["amount"]
      .sum()
      .sort_values(ascending=False)
)

print(categoryTotals)


# ==========================
# MERCHANT ANALYSIS
# ==========================

print("\n========== TOP 10 MERCHANTS ==========")

topMerchants = (
    df.groupby("merchant_name")["amount"]
      .sum()
      .sort_values(ascending=False)
      .head(10)
)

print(topMerchants)

# ==========================
# MONTHLY ANALYSIS
# ==========================

monthlyTotals = (
    df.groupby(["month_number", "month"])["amount"]
      .sum()
      .reset_index()
      .sort_values("month_number")
)

print("\n========== MONTHLY TRANSACTION VALUE ==========")
print(monthlyTotals)

# ==========================
# COUNTRY ANALYSIS
# ==========================

countryTotals = (
    df.groupby("customer_country")["amount"]
      .sum()
      .sort_values(ascending=False)
)

print("\n========== SPENDING BY CUSTOMER COUNTRY ==========")
print(countryTotals)

# ==========================
# FILTERING
# ==========================

fraudTransactions = df[df["is_fraud"] == "Yes"]

print("\n========== FRAUD TRANSACTIONS ==========")
print(fraudTransactions.head())

highValueTransactions = df[df["amount"] > 500]

print("\n========== HIGH VALUE TRANSACTIONS ==========")
print(highValueTransactions.head())

print(f"\nTotal high-value transactions: {len(highValueTransactions)}")

# ==========================
# CHARTS
# ==========================

plt.figure(figsize=(10, 6))

plt.plot(
    monthlyTotals["month"],
    monthlyTotals["amount"],
    marker="o",
    color="darkgreen"
)

plt.title("Monthly Transaction Value")
plt.xlabel("Month")
plt.ylabel(f"Total Amount ({analysisCurrency})")

plt.xticks(rotation=45)

plt.tight_layout()

plt.show()

plt.figure(figsize=(8,5))

countryTotals.plot(
    kind="bar",
    color="darkgreen"
)

plt.title("Transaction Value by Customer Country")
plt.xlabel("Country")
plt.ylabel(f"Total Amount ({analysisCurrency})")

plt.tight_layout()
plt.show()

# ==========================
# CUSTOMER ANALYSIS
# ==========================

topCustomers = (
    df.groupby("customer_id")["amount"]
      .sum()
      .sort_values(ascending=False)
      .head(10)
)

print("\n========== TOP 10 CUSTOMERS ==========")
print(topCustomers)

plt.figure(figsize=(10,6))

topCustomers.sort_values().plot(
    kind="barh",
    color="green"
)

plt.title("Top 10 Customers by Spending")
plt.xlabel(f"Total Spending ({analysisCurrency})")
plt.ylabel("Customer")

plt.tight_layout()

plt.show()

# ==========================
# CUSTOMER SUMMARY
# ==========================

customerSummary = (
    df.groupby("customer_id")["amount"]
      .agg(["count", "sum", "mean"])
)

print("\n========== CUSTOMER SUMMARY ==========")
print(customerSummary.head())

print("\n========== BIGGEST CUSTOMERS ==========")

print(
    customerSummary
    .sort_values("sum", ascending=False)
    .head(10)
)

