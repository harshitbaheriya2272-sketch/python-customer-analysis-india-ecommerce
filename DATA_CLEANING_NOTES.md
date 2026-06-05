# Data Cleaning Notes

The raw dataset was intentionally made messy to show real data-cleaning skills.

Cleaning work completed:
- Removed duplicate order rows: 8
- Standardized text columns such as region, category, payment mode, and delivery status
- Converted order dates into a proper date format
- Converted numeric columns such as order value, discount, delivery days, and rating
- Fixed negative order values by converting them to positive values
- Filled missing discount values using category median discount
- Filled missing city values using the most common city in that region
- Created analysis columns: gross revenue, discount amount, net revenue, return flag, cancellation flag, month, and quarter

Data quality summary:
- Raw rows: 630
- Clean rows: 622
- Unique customers: 174
- Missing discounts filled: 7
- Missing cities filled: 5
