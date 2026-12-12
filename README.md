# Best Makeup for Your Money

A data pipeline and dashboard that helps budget-conscious shoppers, like college students, find the best makeup for their money. The pipeline downloads about 900 makeup products from the free Makeup API, cleans the messy data (prices stored as text, $0.00 prices, web codes like `&trade;` in names, inconsistent tags, and shade lists nested inside each product), and saves clean tables as CSV files. A Streamlit dashboard reads those files and lets you pick a product type, set a budget, and filter to vegan or cruelty-free products, then compare brands by price and rating. Each product has a "Find it" link to a shopping search, so you can check where to buy it today.

## How to run it

1. Open this repository in a GitHub Codespace (Code → Codespaces → Create codespace), or clone it and choose **Reopen in Container** in VS Code. It uses the course's `mafudge/ist356` dev container.
2. Install the packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the pipeline (extract → transform → save):
   ```bash
   python code/pipeline.py
   ```
   It uses the saved download in `cache/products.json`. To download fresh data from the API first, run `python code/pipeline.py --refresh`.
4. Open the dashboard:
   ```bash
   streamlit run code/dashboard.py
   ```
5. Run the tests:
   ```bash
   pytest tests
   ```

## How it's organized

| File | What it does |
| --- | --- |
| `code/extract.py` | Downloads the products from the API with error handling, and caches them in `cache/products.json` |
| `code/transform.py` | Cleans the products and builds the tables (tags in long format, a brand summary, a price pivot table) |
| `code/pipeline.py` | Runs extract → transform → save, and writes three CSV files to `cache/` |
| `code/dashboard.py` | The Streamlit dashboard, built from the pipeline's CSV output |
| `.streamlit/config.toml` | The dashboard's pink and purple theme |
| `code/experiments/` | My earlier versions (v1 and v2), kept to show how the code developed |
| `tests/` | Unit tests for the cleaning functions, and smoke tests for the pipeline and dashboard |

## Data sources

- **Makeup API**: https://makeup-api.herokuapp.com/api/v1/products.json, a free public API with no key required. Each product has a brand, name, price, rating, product type, tags (like vegan or cruelty free), and a list of shades.

**Limitations of the data:** the API's products and prices were collected in 2016-2017, so prices are best for comparing brands rather than for today's exact price, and some prices may be in Canadian dollars because some products come from Canadian stores. Many of the API's original product links no longer work, so the pipeline builds a Google Shopping search link for each product instead.


## AI use statement

I used Claude on this project, which the course AI policy allows.
I chose the topic and the data source, and Claude helped me plan the pipeline
and wrote some of the code, explaining each part so I could understand it. I
ran every step myself, checked the output, and committed each version.

Testing the project myself is how I found its problems. When I clicked the
product links in the dashboard, they didn't work, because the API's links are
from 2016-2017. I asked Claude to fix this for me, and we replaced them with
shopping-search links built from each product's brand and name. I also noticed
the prices didn't match current prices, so we added a note to the dashboard
and listed it as a limitation. Another case where the AI's code needed
changing: the v2 code turned prices into numbers but still counted $0.00
prices as real, which I saw because the minimum price was $0.00. The final
version treats $0.00 as a missing price. I also chose the pink and purple
design for the dashboard.