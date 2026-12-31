# StockSense
Smart inventory, sales analysis and waste prevention (Python, Streamlit).

## Run
    pip install -r requirements.txt
    python sample_data.py      # optional demo data, run once
    streamlit run app.py

## Files
- storage.py: read/save CSV and JSON
- inventory.py: add, update, delete products
- sales.py: record sales
- rules.py: low stock, expiry and waste rules
- analytics.py: totals, best sellers, slow movers
- charts.py: graphs
- app.py: screens
- sample_data.py: demo data
