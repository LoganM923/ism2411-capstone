
"""
ISM2411 Capstone — Retail Sales Analysis
Author: Logan Milancewich
Date: December 2026

Business Questions:
1. Which product category generates the most revenue?
2. Which region has the highest sales?
3. Which months have the strongest sales?

AI Disclosure: I used ChatGPT to help me understand how to make the charts.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

# Create charts folder if it does not exist
os.makedirs("charts", exist_ok=True)

# ── 1. LOAD ──────────────────────────────────────────────

df = pd.read_csv("data/capstone_retail.csv")

print("RAW DATA:")
print("Raw shape:", df.shape)
print(df.head())
print("\nMissing values:")
print(df.isnull().sum())


# ── 2. CLEAN ─────────────────────────────────────────────

# Standardize column names so they are easier to work with
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Convert dates individually so mixed date formats can be handled
df["order_date"] = df["order_date"].apply(
    lambda value: pd.to_datetime(value, errors="coerce")
)

# Remove rows without valid dates because they cannot be
# included in the monthly sales analysis
df = df.dropna(subset=["order_date"])

# Convert unit prices from dollar strings into numbers
df["unit_price"] = (
    df["unit_price"].astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)
df["unit_price"] = pd.to_numeric(
    df["unit_price"], errors="coerce"
)

# Remove missing prices because revenue cannot be calculated
df = df.dropna(subset=["unit_price"])

# Exclude negative prices because this analysis focuses on
# regular sales rather than returns
df = df[df["unit_price"] >= 0]

# Remove rows with missing quantities because revenue cannot
# be calculated accurately without a quantity
df["quantity_sold"] = pd.to_numeric(
    df["quantity_sold"], errors="coerce"
)
df = df.dropna(subset=["quantity_sold"])

# Remove the extreme 9999 quantity values because they appear
# to be data-entry errors rather than realistic sales
df = df[df["quantity_sold"] != 9999]

# Standardize category names by removing spaces and
# making capitalization consistent
df["product_category"] = (
    df["product_category"].str.strip().str.lower()
)

# Correct misspelled product categories
df["product_category"] = df["product_category"].replace({
    "electronix": "electronics",
    "furnitu re": "furniture"
})

df["product_category"] = df["product_category"].str.title()

# Standardize region names and label missing regions Unknown
df["region"] = df["region"].str.strip().str.title()
df["region"] = df["region"].fillna("Unknown")

# Remove duplicate records to avoid counting sales twice
df = df.drop_duplicates()

print("\nCLEANED DATA:")
print("Clean shape:", df.shape)
print(df.isnull().sum())


# ── 3. DERIVED COLUMNS ───────────────────────────────────

# Calculate revenue for each sales record
df["revenue"] = df["unit_price"] * df["quantity_sold"]

# Extract month for monthly sales analysis
df["month"] = df["order_date"].dt.month


# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────

print("\nDESCRIPTIVE STATISTICS:")
print(df.describe())

# Save the cleaned dataset for future use
df.to_csv("data/clean_data.csv", index=False)


# ── 5. BUSINESS QUESTION 1 ───────────────────────────────

# Which product category generates the most revenue?

category_revenue = (
    df.groupby("product_category")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

print("\nREVENUE BY PRODUCT CATEGORY:")
print(category_revenue)

top_category = category_revenue.idxmax()
top_category_revenue = category_revenue.max()

print("\nTop category:", top_category)
print("Revenue:", round(top_category_revenue, 2))

# Create category revenue chart
plt.figure(figsize=(10, 6))
category_revenue.plot(kind="bar")

plt.title("Revenue by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Revenue ($)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig("charts/category_revenue.png",
            dpi=150, bbox_inches="tight")
plt.show()
plt.close()


# ── 6. BUSINESS QUESTION 2 ───────────────────────────────

# Which region has the highest sales?

# Exclude Unknown because its sales cannot be assigned
# to a specific geographic region
region_data = df[df["region"] != "Unknown"]

region_revenue = (
    region_data.groupby("region")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

print("\nREVENUE BY REGION:")
print(region_revenue)

top_region = region_revenue.idxmax()
top_region_revenue = region_revenue.max()

print("\nTop region:", top_region)
print("Revenue:", round(top_region_revenue, 2))

# Create regional revenue chart
plt.figure(figsize=(9, 6))
region_revenue.plot(kind="bar")

plt.title("Revenue by Region")
plt.xlabel("Region")
plt.ylabel("Revenue ($)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("charts/region_revenue.png",
            dpi=150, bbox_inches="tight")
plt.show()
plt.close()


# ── 7. BUSINESS QUESTION 3 ───────────────────────────────

# Which months have the strongest sales?

monthly_revenue = (
    df.groupby("month")["revenue"]
    .sum()
    .reindex(range(1, 13), fill_value=0)
)

# Use month names instead of numbers
month_names = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
]

monthly_revenue.index = month_names

print("\nREVENUE BY MONTH:")
print(monthly_revenue)

top_month = monthly_revenue.idxmax()
top_month_revenue = monthly_revenue.max()

print("\nStrongest month:", top_month)
print("Revenue:", round(top_month_revenue, 2))

# Create monthly revenue chart
plt.figure(figsize=(11, 6))
monthly_revenue.plot(kind="bar")

plt.title("Monthly Retail Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue ($)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig("charts/monthly_revenue.png",
            dpi=150, bbox_inches="tight")
plt.show()
plt.close()


# ── 8. SAVE CLEAN DATA ───────────────────────────────────

df.to_csv("data/clean_data.csv", index=False)

