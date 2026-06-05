# Python Data Cleaning and Customer Analysis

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
