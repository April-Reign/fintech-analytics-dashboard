# Fintech Analytics Dashboard

An interactive fintech analytics dashboard built with Python, pandas, Plotly, and Streamlit.

The project analyzes synthetic transaction and customer data to surface business KPIs, customer behavior, transaction trends, and fraud patterns through an interactive dashboard.

## Features

- Interactive KPI dashboard
- Multi-dimensional filtering by:
  - Customer country
  - Transaction type
  - Transaction status
  - Customer plan
  - Age group
  - Date range
- Transaction volume analysis
- Monthly transaction trends
- Top merchants
- Top customers
- Customer plan analysis
- Age-group analysis
- Fraud analysis
- Geographic transaction analysis
- Interactive transaction table
- Downloadable filtered CSV data

## Technologies

- Python
- pandas
- Streamlit
- Plotly
- CSV data processing
- Virtual environments

## Data Analysis Techniques

- Data inspection and cleaning
- DataFrame operations
- Dataset joins with `merge()`
- Grouped aggregations with `groupby()`
- Summary statistics
- KPI development
- Datetime feature engineering
- Categorical analysis
- Multi-dimensional filtering
- Fraud segmentation
- Customer segmentation
- Interactive data visualization

## Dataset

This project uses synthetic fintech transaction and customer data created for portfolio and analytics practice.

The transaction dataset includes:

- Transaction ID
- Timestamp
- Customer ID
- Transaction type
- Merchant category
- Merchant
- Transaction amount
- Currency
- Customer country
- Transaction country
- Card-present status
- Transaction status
- Fraud flag

The customer dataset includes demographic and account-plan information used for customer segmentation and analysis.

## Dashboard Sections

### Overview

Provides high-level KPIs, spending by merchant category, and monthly transaction trends.

### Customers

Analyzes top customers, merchant activity, customer plans, and age groups.

### Fraud Analysis

Examines fraudulent transaction volume, transaction types, countries, and high-value fraud records.

### Geography

Analyzes transaction volume and customer distribution by country.

### Transactions

Provides a detailed interactive transaction table and downloadable filtered data.

## Run Locally

Create and activate a virtual environment, then install the required packages:

```bash
pip install -r requirements.txt
python -m streamlit run app.py
