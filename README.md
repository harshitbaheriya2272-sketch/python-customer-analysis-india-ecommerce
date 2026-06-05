# Python Data Cleaning and Customer Analysis

This project analyzes a fictional India e-commerce customer order dataset using Python.

The main goal was to practice a complete data analyst workflow: cleaning messy order data, creating useful business columns, summarizing performance, building charts, and preparing a short PDF report.

## Questions I Worked On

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
- CSV files

## Project Structure

```text
data/raw/       Messy raw dataset
data/cleaned/   Cleaned dataset and customer summary
src/            Python project script
charts/         Analysis charts
report/         PDF report and preview image
```

## Key Results

- Total orders: 620
- Total customers: 174
- Net revenue: 2,125,075
- Average order value: 4,259
- Return rate: 12.5%
- Cancellation rate: 7.2%
- Best category: Electronics
- Best region: North
- Best acquisition channel: Marketplace

## Business Recommendations

- Electronics should be watched closely because it brings the highest revenue.
- Categories with higher return rates need better product checks, descriptions, or customer support.
- Marketplace is the strongest acquisition channel, so it can be used as a benchmark for other channels.
- High-value customers should be targeted with retention offers instead of giving broad discounts to everyone.
- Monthly trends should be reviewed before festive-season demand planning.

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
