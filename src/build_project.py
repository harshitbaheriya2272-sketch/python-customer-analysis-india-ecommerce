from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "india_ecommerce_customer_orders_raw.csv"
CLEAN_PATH = ROOT / "data" / "cleaned" / "india_ecommerce_customer_orders_cleaned.csv"
CUSTOMER_PATH = ROOT / "data" / "cleaned" / "customer_summary.csv"
CHART_DIR = ROOT / "charts"
REPORT_DIR = ROOT / "report"


random.seed(42)
np.random.seed(42)


def money(value: float) -> str:
    return f"{int(round(value)):,}"


def generate_raw_data() -> pd.DataFrame:
    cities = {
        "North": ["Delhi", "Jaipur", "Lucknow", "Chandigarh"],
        "South": ["Bengaluru", "Chennai", "Hyderabad", "Kochi"],
        "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
        "East": ["Kolkata", "Bhubaneswar", "Guwahati", "Patna"],
    }
    categories = {
        "Electronics": (1800, 24000),
        "Fashion": (399, 4999),
        "Home & Kitchen": (599, 8999),
        "Beauty": (199, 2999),
        "Grocery": (149, 2499),
        "Sports": (499, 5999),
    }
    payment_modes = ["UPI", "Credit Card", "Debit Card", "COD", "Net Banking", "Wallet"]
    acquisition_channels = ["Instagram", "Google Search", "Referral", "Marketplace", "Email", "YouTube"]
    segments = ["New", "Returning", "Loyal"]
    delivery_statuses = ["Delivered", "Returned", "Cancelled"]

    customer_ids = [f"CUST{1000 + i}" for i in range(1, 181)]
    customer_profiles = {}
    for customer_id in customer_ids:
        region = random.choice(list(cities.keys()))
        segment = random.choices(segments, weights=[0.55, 0.32, 0.13])[0]
        customer_profiles[customer_id] = {
            "region": region,
            "city": random.choice(cities[region]),
            "segment": segment,
            "channel": random.choice(acquisition_channels),
        }

    rows = []
    start_date = datetime(2025, 1, 1)
    order_id = 10001
    for _ in range(620):
        customer_id = random.choice(customer_ids)
        profile = customer_profiles[customer_id]
        category = random.choices(
            list(categories.keys()),
            weights=[0.26, 0.20, 0.17, 0.13, 0.15, 0.09],
        )[0]
        low, high = categories[category]
        order_value = round(random.uniform(low, high), 2)
        discount_pct = round(max(0, np.random.normal(11, 7)), 1)
        discount_pct = min(discount_pct, 45)

        if profile["segment"] == "Loyal":
            order_value *= random.uniform(1.10, 1.35)
            discount_pct *= random.uniform(0.75, 0.95)
        elif profile["segment"] == "New":
            discount_pct *= random.uniform(1.0, 1.25)

        status = random.choices(delivery_statuses, weights=[0.84, 0.09, 0.07])[0]
        if category == "Fashion":
            status = random.choices(delivery_statuses, weights=[0.78, 0.16, 0.06])[0]
        if random.random() < 0.03:
            status = "Returned"

        order_date = start_date + timedelta(days=random.randint(0, 364))
        days_to_deliver = random.randint(2, 9) if status == "Delivered" else ""
        satisfaction = ""
        if status == "Delivered":
            satisfaction = int(np.clip(np.random.normal(4.1, 0.8), 1, 5))
        elif status == "Returned":
            satisfaction = int(np.clip(np.random.normal(2.6, 0.9), 1, 5))

        rows.append(
            {
                "order_id": f"ORD{order_id}",
                "customer_id": customer_id,
                "order_date": order_date.strftime("%d-%m-%Y"),
                "region": profile["region"],
                "city": profile["city"],
                "customer_segment": profile["segment"],
                "category": category,
                "order_value": round(order_value, 2),
                "discount_pct": round(discount_pct, 1),
                "payment_mode": random.choice(payment_modes),
                "delivery_status": status,
                "days_to_deliver": days_to_deliver,
                "customer_rating": satisfaction,
                "acquisition_channel": profile["channel"],
            }
        )
        order_id += 1

    raw = pd.DataFrame(rows)

    duplicate_rows = raw.sample(10, random_state=7)
    raw = pd.concat([raw, duplicate_rows], ignore_index=True)

    messy_index = raw.sample(35, random_state=9).index
    raw.loc[messy_index[:8], "region"] = raw.loc[messy_index[:8], "region"].str.lower()
    raw.loc[messy_index[8:15], "category"] = raw.loc[messy_index[8:15], "category"].str.upper()
    raw.loc[messy_index[15:22], "payment_mode"] = raw.loc[messy_index[15:22], "payment_mode"].str.lower()
    raw.loc[messy_index[22:28], "customer_rating"] = np.nan
    raw.loc[messy_index[28:35], "discount_pct"] = np.nan
    raw.loc[raw.sample(5, random_state=11).index, "city"] = ""
    raw.loc[raw.sample(4, random_state=12).index, "order_value"] = raw["order_value"] * -1

    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(RAW_PATH, index=False)
    return raw


def clean_data(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    df = raw.copy()
    initial_rows = len(df)

    df = df.drop_duplicates()
    duplicates_removed = initial_rows - len(df)

    text_cols = [
        "region",
        "city",
        "customer_segment",
        "category",
        "payment_mode",
        "delivery_status",
        "acquisition_channel",
    ]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    title_cols = ["region", "city", "customer_segment", "category", "delivery_status", "acquisition_channel"]
    for col in title_cols:
        df[col] = df[col].str.title()

    df["payment_mode"] = df["payment_mode"].str.upper()
    df["payment_mode"] = df["payment_mode"].replace({"CREDIT CARD": "Credit Card", "DEBIT CARD": "Debit Card"})
    df["category"] = df["category"].replace({"Home & Kitchen": "Home & Kitchen"})

    df["order_date"] = pd.to_datetime(df["order_date"], format="%d-%m-%Y", errors="coerce")
    df["order_value"] = pd.to_numeric(df["order_value"], errors="coerce").abs()
    df["discount_pct"] = pd.to_numeric(df["discount_pct"], errors="coerce")
    df["days_to_deliver"] = pd.to_numeric(df["days_to_deliver"], errors="coerce")
    df["customer_rating"] = pd.to_numeric(df["customer_rating"], errors="coerce")

    missing_discount = int(df["discount_pct"].isna().sum())
    df["discount_pct"] = df.groupby("category")["discount_pct"].transform(lambda s: s.fillna(s.median()))
    df["city"] = df["city"].replace("", np.nan)
    missing_city = int(df["city"].isna().sum())
    df["city"] = df.groupby("region")["city"].transform(lambda s: s.fillna(s.mode().iloc[0]))

    delivered_mask = df["delivery_status"].eq("Delivered")
    df.loc[delivered_mask, "days_to_deliver"] = df.loc[delivered_mask, "days_to_deliver"].fillna(
        df.loc[delivered_mask, "days_to_deliver"].median()
    )
    df["customer_rating"] = df["customer_rating"].fillna(df.groupby("category")["customer_rating"].transform("median"))

    df["gross_revenue"] = df["order_value"].round(2)
    df["discount_amount"] = (df["order_value"] * df["discount_pct"] / 100).round(2)
    df["net_revenue"] = np.where(
        df["delivery_status"].eq("Delivered"),
        df["order_value"] - df["discount_amount"],
        0,
    ).round(2)
    df["return_flag"] = df["delivery_status"].eq("Returned").astype(int)
    df["cancel_flag"] = df["delivery_status"].eq("Cancelled").astype(int)
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    df["quarter"] = "Q" + df["order_date"].dt.quarter.astype(str)

    df = df.sort_values(["order_date", "order_id"]).reset_index(drop=True)

    customer_summary = (
        df.groupby("customer_id")
        .agg(
            orders=("order_id", "nunique"),
            net_revenue=("net_revenue", "sum"),
            average_order_value=("net_revenue", "mean"),
            returns=("return_flag", "sum"),
            cancellations=("cancel_flag", "sum"),
            avg_rating=("customer_rating", "mean"),
            first_order_date=("order_date", "min"),
            last_order_date=("order_date", "max"),
            region=("region", "first"),
            city=("city", "first"),
            main_segment=("customer_segment", "first"),
            main_channel=("acquisition_channel", "first"),
        )
        .reset_index()
    )
    customer_summary["return_rate"] = customer_summary["returns"] / customer_summary["orders"]
    customer_summary["customer_value_segment"] = pd.qcut(
        customer_summary["net_revenue"].rank(method="first"),
        q=4,
        labels=["Low Value", "Medium Value", "High Value", "Top Value"],
    )

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)
    customer_summary.to_csv(CUSTOMER_PATH, index=False)

    quality = {
        "initial_rows": initial_rows,
        "final_rows": len(df),
        "duplicates_removed": duplicates_removed,
        "missing_discount_filled": missing_discount,
        "missing_city_filled": missing_city,
        "unique_customers": df["customer_id"].nunique(),
    }
    return df, customer_summary, quality


def chart_bar(data: pd.DataFrame, x: str, y: str, title: str, filename: str, color: str = "#2563eb") -> Path:
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(data[x], data[y], color=color)
    ax.set_title(title, fontsize=15, weight="bold", pad=14)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.tick_params(axis="x", rotation=20)
    for bar in bars:
        value = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, value, money(value), ha="center", va="bottom", fontsize=9)
    path = CHART_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_line(data: pd.DataFrame, title: str, filename: str) -> Path:
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(data["month"], data["net_revenue"], color="#0f766e", marker="o", linewidth=2.5, label="Net revenue")
    ax2 = ax.twinx()
    ax2.plot(data["month"], data["orders"], color="#f97316", marker="o", linewidth=2, label="Orders")
    ax.set_title(title, fontsize=15, weight="bold", pad=14)
    ax.set_xlabel("")
    ax.set_ylabel("Net revenue")
    ax2.set_ylabel("Orders")
    ax.grid(axis="y", alpha=0.25)
    ax.tick_params(axis="x", rotation=35)
    ax.spines[["top", "right"]].set_visible(False)
    ax2.spines[["top"]].set_visible(False)
    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, loc="upper left")
    path = CHART_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_scatter(customer_summary: pd.DataFrame, filename: str) -> Path:
    fig, ax = plt.subplots(figsize=(9, 5))
    colors_map = {
        "Low Value": "#94a3b8",
        "Medium Value": "#38bdf8",
        "High Value": "#22c55e",
        "Top Value": "#f97316",
    }
    for segment, group in customer_summary.groupby("customer_value_segment"):
        ax.scatter(
            group["orders"],
            group["net_revenue"],
            s=60,
            alpha=0.78,
            label=str(segment),
            color=colors_map[str(segment)],
            edgecolor="white",
            linewidth=0.5,
        )
    ax.set_title("Customer Value Segments: Order Frequency vs Revenue", fontsize=15, weight="bold", pad=14)
    ax.set_xlabel("Orders per customer")
    ax.set_ylabel("Net revenue")
    ax.grid(alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(title="Segment")
    path = CHART_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def analyze(df: pd.DataFrame, customer_summary: pd.DataFrame) -> dict:
    total_orders = df["order_id"].nunique()
    total_customers = df["customer_id"].nunique()
    net_revenue = df["net_revenue"].sum()
    delivered_orders = int(df["delivery_status"].eq("Delivered").sum())
    return_rate = df["return_flag"].mean()
    cancel_rate = df["cancel_flag"].mean()
    aov = df.loc[df["net_revenue"] > 0, "net_revenue"].mean()

    category = (
        df.groupby("category")
        .agg(orders=("order_id", "nunique"), net_revenue=("net_revenue", "sum"), return_rate=("return_flag", "mean"))
        .reset_index()
        .sort_values("net_revenue", ascending=False)
    )
    region = (
        df.groupby("region")
        .agg(orders=("order_id", "nunique"), net_revenue=("net_revenue", "sum"), avg_rating=("customer_rating", "mean"))
        .reset_index()
        .sort_values("net_revenue", ascending=False)
    )
    channel = (
        df.groupby("acquisition_channel")
        .agg(customers=("customer_id", "nunique"), net_revenue=("net_revenue", "sum"))
        .reset_index()
        .sort_values("net_revenue", ascending=False)
    )
    monthly = (
        df.groupby("month")
        .agg(orders=("order_id", "nunique"), net_revenue=("net_revenue", "sum"))
        .reset_index()
        .sort_values("month")
    )
    segment = (
        customer_summary.groupby("customer_value_segment", observed=True)
        .agg(customers=("customer_id", "nunique"), net_revenue=("net_revenue", "sum"), avg_orders=("orders", "mean"))
        .reset_index()
    )

    top_category = category.iloc[0]
    top_region = region.iloc[0]
    top_channel = channel.iloc[0]
    top_customers = customer_summary.sort_values("net_revenue", ascending=False).head(10)

    CHART_DIR.mkdir(parents=True, exist_ok=True)
    charts = {
        "category_revenue": chart_bar(category, "category", "net_revenue", "Net Revenue by Category", "category_revenue.png", "#2563eb"),
        "region_revenue": chart_bar(region, "region", "net_revenue", "Net Revenue by Region", "region_revenue.png", "#0f766e"),
        "channel_revenue": chart_bar(channel, "acquisition_channel", "net_revenue", "Net Revenue by Acquisition Channel", "channel_revenue.png", "#7c3aed"),
        "monthly_trend": chart_line(monthly, "Monthly Net Revenue and Order Trend", "monthly_revenue_orders.png"),
        "customer_segments": chart_scatter(customer_summary, "customer_value_segments.png"),
    }

    results = {
        "kpis": {
            "total_orders": total_orders,
            "total_customers": total_customers,
            "delivered_orders": delivered_orders,
            "net_revenue": net_revenue,
            "average_order_value": aov,
            "return_rate": return_rate,
            "cancel_rate": cancel_rate,
        },
        "tables": {
            "category": category,
            "region": region,
            "channel": channel,
            "monthly": monthly,
            "segment": segment,
            "top_customers": top_customers,
        },
        "insights": [
            f"{top_category['category']} is the strongest revenue category, contributing {money(top_category['net_revenue'])} in net revenue.",
            f"{top_region['region']} is the highest revenue region with {money(top_region['net_revenue'])} in net revenue.",
            f"{top_channel['acquisition_channel']} is the top acquisition channel, generating {money(top_channel['net_revenue'])} in net revenue.",
            f"The overall return rate is {return_rate:.1%}; returned orders should be reviewed by category, especially where return rates are above average.",
            "Top-value customers place repeat orders and generate a meaningful share of revenue, so retention campaigns should be prioritized.",
        ],
        "recommendations": [
            "Focus growth campaigns on the best revenue categories while monitoring return rate by category.",
            "Create a retention offer for high-value and loyal customers instead of giving heavy discounts to everyone.",
            "Improve delivery and product quality checks for categories with higher returns.",
            "Use the highest-performing acquisition channel as the main campaign benchmark.",
        ],
        "charts": charts,
    }
    return results


def write_markdown_outputs(results: dict, quality: dict) -> None:
    k = results["kpis"]
    category = results["tables"]["category"]
    region = results["tables"]["region"]
    channel = results["tables"]["channel"]
    top_customers = results["tables"]["top_customers"]

    summary = f"""# Project Summary

Project: Python Data Cleaning and Customer Analysis

Dataset: Fictional India e-commerce customer orders

Tools used:
- Python
- Pandas
- Matplotlib
- Data cleaning
- Customer analysis
- Business reporting

Key KPIs:
- Total orders: {k['total_orders']}
- Total customers: {k['total_customers']}
- Delivered orders: {k['delivered_orders']}
- Net revenue: {money(k['net_revenue'])}
- Average order value: {money(k['average_order_value'])}
- Return rate: {k['return_rate']:.1%}
- Cancellation rate: {k['cancel_rate']:.1%}

Main findings:
1. {results['insights'][0]}
2. {results['insights'][1]}
3. {results['insights'][2]}
4. {results['insights'][3]}
5. {results['insights'][4]}
"""
    (ROOT / "PROJECT_SUMMARY.md").write_text(summary, encoding="utf-8")

    results_md = "# Result Highlights\n\n"
    results_md += "## Revenue by Category\n\n" + category.to_markdown(index=False) + "\n\n"
    results_md += "## Revenue by Region\n\n" + region.to_markdown(index=False) + "\n\n"
    results_md += "## Revenue by Acquisition Channel\n\n" + channel.to_markdown(index=False) + "\n\n"
    results_md += "## Top Customers\n\n" + top_customers[
        ["customer_id", "orders", "net_revenue", "average_order_value", "region", "main_segment", "customer_value_segment"]
    ].to_markdown(index=False) + "\n\n"
    (ROOT / "RESULT_HIGHLIGHTS.md").write_text(results_md, encoding="utf-8")

    cleaning = f"""# Data Cleaning Notes

The raw dataset was intentionally made messy to show real data-cleaning skills.

Cleaning work completed:
- Removed duplicate order rows: {quality['duplicates_removed']}
- Standardized text columns such as region, category, payment mode, and delivery status
- Converted order dates into a proper date format
- Converted numeric columns such as order value, discount, delivery days, and rating
- Fixed negative order values by converting them to positive values
- Filled missing discount values using category median discount
- Filled missing city values using the most common city in that region
- Created analysis columns: gross revenue, discount amount, net revenue, return flag, cancellation flag, month, and quarter

Data quality summary:
- Raw rows: {quality['initial_rows']}
- Clean rows: {quality['final_rows']}
- Unique customers: {quality['unique_customers']}
- Missing discounts filled: {quality['missing_discount_filled']}
- Missing cities filled: {quality['missing_city_filled']}
"""
    (ROOT / "DATA_CLEANING_NOTES.md").write_text(cleaning, encoding="utf-8")

    explain = """# How To Explain This Project

Short interview explanation:

I built a Python data cleaning and customer analysis project using fictional India e-commerce order data. The raw dataset had common business data problems such as duplicate rows, inconsistent text formatting, missing values, and invalid negative order values. I cleaned the data using Pandas, created new analysis columns, and summarized customer behavior by category, region, acquisition channel, and customer value segment.

What I practiced:
- Reading CSV files in Python
- Cleaning messy data with Pandas
- Handling duplicates and missing values
- Creating business KPIs
- Grouping and summarizing data
- Creating charts
- Writing business insights and recommendations

Main business recommendation:

The company should focus on the highest revenue categories and channels, but also reduce avoidable returns. For customer growth, the company should create targeted retention campaigns for high-value and loyal customers instead of giving broad discounts to all customers.
"""
    (ROOT / "HOW_TO_EXPLAIN_THIS_PROJECT.md").write_text(explain, encoding="utf-8")

    linkedin = f"""I completed my third data analytics portfolio project: Python Data Cleaning and Customer Analysis for an India E-commerce business.

In this project, I worked with a messy fictional customer-order dataset and used Python to clean, analyze, and visualize the data.

What I did:
- Removed duplicate records
- Fixed inconsistent text formatting
- Handled missing values
- Converted dates and numeric columns
- Created revenue, return, cancellation, month, and customer value fields
- Analyzed categories, regions, channels, trends, and customer segments
- Built charts and a PDF insight report

Key insights:
- Net revenue: {money(k['net_revenue'])}
- Total orders: {k['total_orders']}
- Total customers: {k['total_customers']}
- Best category: {category.iloc[0]['category']}
- Best region: {region.iloc[0]['region']}
- Best acquisition channel: {channel.iloc[0]['acquisition_channel']}
- Return rate: {k['return_rate']:.1%}

Tools used:
- Python
- Pandas
- Matplotlib
- Data cleaning
- Business analysis

This project helped me practice how a data analyst turns messy raw data into clean datasets, charts, insights, and recommendations.

#DataAnalytics #Python #Pandas #DataCleaning #DataVisualization #PortfolioProject #LearningInPublic
"""
    (ROOT / "LINKEDIN_POST.txt").write_text(linkedin, encoding="utf-8")

    readme = f"""# Python Data Cleaning and Customer Analysis

This is a beginner-friendly but professional data analytics portfolio project.

The project uses a fictional India e-commerce customer-order dataset. The goal is to clean messy raw data, analyze customer and sales behavior, create charts, and write business recommendations.

## Business Questions

1. Which product categories generate the most net revenue?
2. Which regions perform best?
3. Which acquisition channels bring the highest revenue?
4. What is the return and cancellation pattern?
5. Which customers are high-value customers?
6. What actions should the business take next?

## Tools Used

- Python
- Pandas
- Matplotlib
- ReportLab
- CSV
- Business analysis

## Project Structure

```text
data/raw/       Messy raw dataset
data/cleaned/   Cleaned dataset and customer summary
src/            Python project script
charts/         Analysis charts
report/         PDF report and preview image
```

## Key Results

- Total orders: {k['total_orders']}
- Total customers: {k['total_customers']}
- Net revenue: {money(k['net_revenue'])}
- Average order value: {money(k['average_order_value'])}
- Return rate: {k['return_rate']:.1%}
- Cancellation rate: {k['cancel_rate']:.1%}
- Best category: {category.iloc[0]['category']}
- Best region: {region.iloc[0]['region']}
- Best acquisition channel: {channel.iloc[0]['acquisition_channel']}

## Business Recommendations

- Focus growth campaigns on the highest revenue category.
- Improve return control for categories with higher return rates.
- Use the top acquisition channel as a campaign benchmark.
- Build retention campaigns for high-value customers.
- Monitor monthly revenue and order trends before festive-season demand.

## How To Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the project:

```bash
python src/build_project.py
```

The script will generate the raw dataset, cleaned dataset, charts, and PDF report.
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    (ROOT / "requirements.txt").write_text("pandas\nmatplotlib\nnumpy\nreportlab\npillow\ntabulate\n", encoding="utf-8")


def make_report(results: dict, quality: dict) -> Path:
    k = results["kpis"]
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="TitleCustom", parent=styles["Title"], fontSize=22, textColor=colors.HexColor("#0f172a")))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], fontSize=14, textColor=colors.HexColor("#0f766e"), spaceBefore=12))
    styles.add(ParagraphStyle(name="BodyCustom", parent=styles["BodyText"], fontSize=10.5, leading=14))

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORT_DIR / "python_customer_analysis_report.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story = []

    story.append(Paragraph("Python Data Cleaning and Customer Analysis", styles["TitleCustom"]))
    story.append(Paragraph("India E-commerce Customer Orders", styles["BodyCustom"]))
    story.append(Spacer(1, 0.18 * inch))

    story.append(Paragraph("Executive Summary", styles["Section"]))
    for insight in results["insights"]:
        story.append(Paragraph(f"- {insight}", styles["BodyCustom"]))
    story.append(Spacer(1, 0.15 * inch))

    kpi_table = [
        ["Metric", "Value"],
        ["Total orders", f"{k['total_orders']}"],
        ["Total customers", f"{k['total_customers']}"],
        ["Delivered orders", f"{k['delivered_orders']}"],
        ["Net revenue", money(k["net_revenue"])],
        ["Average order value", money(k["average_order_value"])],
        ["Return rate", f"{k['return_rate']:.1%}"],
        ["Cancellation rate", f"{k['cancel_rate']:.1%}"],
    ]
    table = Table(kpi_table, colWidths=[2.4 * inch, 2.2 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(Paragraph("KPI Summary", styles["Section"]))
    story.append(table)
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Data Cleaning Work", styles["Section"]))
    cleaning_lines = [
        f"Removed duplicate rows: {quality['duplicates_removed']}",
        "Standardized text fields and payment mode values",
        "Converted date and numeric columns into analysis-ready formats",
        f"Filled missing discounts: {quality['missing_discount_filled']}",
        f"Filled missing city values: {quality['missing_city_filled']}",
        "Created net revenue, return flag, cancellation flag, month, quarter, and customer value segment fields",
    ]
    for line in cleaning_lines:
        story.append(Paragraph(f"- {line}", styles["BodyCustom"]))

    story.append(PageBreak())
    story.append(Paragraph("Visual Analysis", styles["Section"]))
    for key in ["category_revenue", "region_revenue", "channel_revenue", "monthly_trend", "customer_segments"]:
        story.append(Image(str(results["charts"][key]), width=6.8 * inch, height=3.65 * inch))
        story.append(Spacer(1, 0.12 * inch))

    story.append(PageBreak())
    story.append(Paragraph("Recommendations", styles["Section"]))
    for recommendation in results["recommendations"]:
        story.append(Paragraph(f"- {recommendation}", styles["BodyCustom"]))

    story.append(Spacer(1, 0.18 * inch))
    story.append(Paragraph("Portfolio Positioning", styles["Section"]))
    story.append(
        Paragraph(
            "This project demonstrates a complete beginner data analyst workflow: messy data intake, cleaning, KPI creation, grouped analysis, visualization, insight writing, and business recommendations.",
            styles["BodyCustom"],
        )
    )

    doc.build(story)
    return path


def make_preview_image(report_path: Path, results: dict) -> None:
    from PIL import Image as PILImage
    from PIL import ImageDraw, ImageFont

    preview = REPORT_DIR / "python_customer_analysis_report_preview.png"
    img = PILImage.new("RGB", (1400, 900), "white")
    draw = ImageDraw.Draw(img)
    try:
        title_font = ImageFont.truetype("arial.ttf", 48)
        header_font = ImageFont.truetype("arial.ttf", 30)
        body_font = ImageFont.truetype("arial.ttf", 24)
    except OSError:
        title_font = header_font = body_font = None

    draw.rectangle([0, 0, 1400, 105], fill="#0f766e")
    draw.text((55, 28), "Python Data Cleaning and Customer Analysis", fill="white", font=title_font)
    draw.text((55, 140), "India E-commerce Customer Orders", fill="#0f172a", font=header_font)
    draw.text((55, 200), "Portfolio project using Python, Pandas, Matplotlib, and business analysis.", fill="#334155", font=body_font)

    k = results["kpis"]
    cards = [
        ("Total orders", f"{k['total_orders']}"),
        ("Customers", f"{k['total_customers']}"),
        ("Net revenue", money(k["net_revenue"])),
        ("Return rate", f"{k['return_rate']:.1%}"),
    ]
    x = 55
    for label, value in cards:
        draw.rounded_rectangle([x, 285, x + 285, 415], radius=18, fill="#f8fafc", outline="#cbd5e1")
        draw.text((x + 28, 315), label, fill="#475569", font=body_font)
        draw.text((x + 28, 355), value, fill="#0f766e", font=header_font)
        x += 320

    draw.text((55, 475), "Key Analyst Work", fill="#0f172a", font=header_font)
    bullets = [
        "Cleaned duplicate, inconsistent, missing, and invalid values",
        "Created revenue, return, cancellation, month, and customer fields",
        "Analyzed category, region, acquisition channel, and customer segments",
        "Built charts and a PDF insight report with recommendations",
    ]
    y = 530
    for bullet in bullets:
        draw.text((80, y), f"- {bullet}", fill="#334155", font=body_font)
        y += 48

    draw.text((55, 780), f"Report file: {report_path.name}", fill="#64748b", font=body_font)
    img.save(preview)


def main() -> None:
    raw = generate_raw_data()
    cleaned, customer_summary, quality = clean_data(raw)
    results = analyze(cleaned, customer_summary)
    write_markdown_outputs(results, quality)
    report_path = make_report(results, quality)
    make_preview_image(report_path, results)
    print(f"Project built at: {ROOT}")
    print(f"Raw rows: {quality['initial_rows']} | Clean rows: {quality['final_rows']}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
