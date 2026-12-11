"""
dashboard.py — Best Makeup for Your Money.

    streamlit run code/dashboard.py

Reads the CSV files that code/pipeline.py saves in cache/, and lets a shopper pick
a product type, a budget and labels (vegan, cruelty free), then compare brands
by price and rating.
"""

import math
import os

import pandas as pd
import plotly.express as px
import streamlit as st

from transform import brand_summary

PRODUCTS_FILE = "cache/products_clean.csv"
TAGS_FILE = "cache/product_tags.csv"

# Shades of pink and purple for the charts (the page colors are in
# .streamlit/config.toml). Pinks and purples alternate so neighbors differ.
PINK = "#D63384"
PURPLE = "#9B5DE5"
PINKS_AND_PURPLES = ["#D63384", "#7B2CBF", "#F48FB1", "#B388EB", "#C2185B",
                     "#9B5DE5", "#FF80AB", "#5A189A", "#F06292", "#C77DFF"]

st.set_page_config(page_title="Best Makeup for Your Money", page_icon="💄",
                   layout="wide")
st.title("Best Makeup for Your Money")
st.caption("For budget-conscious shoppers: compare makeup brands by price, rating "
           "and labels. Data: the Makeup API (makeup-api.herokuapp.com).")
st.caption("Note: the API's prices were collected in 2016-2017 and some may be in "
           "Canadian dollars, so they are best for comparing brands, not for "
           "today's exact price. Use \"Find it\" to check current prices.")

if not os.path.exists(PRODUCTS_FILE):
    st.error("No data yet. Run the pipeline first: python code/pipeline.py")
    st.stop()


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """The pipeline's output: products and their tags."""
    products = pd.read_csv(PRODUCTS_FILE)
    products["tags"] = products["tags"].fillna("")
    return products, pd.read_csv(TAGS_FILE)


products, tags = load_data()

# --- Filters --------------------------------------------------------------------
types = sorted(products["product_type"].unique())
product_type = st.sidebar.selectbox(
    "Product type", types,
    index=types.index("Lipstick") if "Lipstick" in types else 0,
    key="product_type")
top_price = math.ceil(products["price"].max())
max_price = st.sidebar.slider("Max price ($)", 1, top_price, top_price,
                              key="max_price")
vegan_only = st.sidebar.checkbox("Vegan only", key="vegan")
cruelty_free_only = st.sidebar.checkbox("Cruelty free only", key="cruelty_free")

shown = products[(products["product_type"] == product_type)
                 & (products["price"] <= max_price)]
if vegan_only:
    shown = shown[shown["vegan"]]
if cruelty_free_only:
    shown = shown[shown["cruelty_free"]]

if shown.empty:
    st.warning("No products match these filters. Try a higher price or fewer labels.")
    st.stop()

# --- The numbers ----------------------------------------------------------------
cheapest = shown.loc[shown["price"].idxmin()]
col1, col2, col3, col4 = st.columns(4)
col1.metric("Products", len(shown))
col2.metric("Brands", shown["brand"].nunique())
col3.metric("Median price", f"${shown['price'].median():.2f}")
col4.metric("Cheapest", f"${cheapest['price']:.2f}", cheapest["brand"],
            delta_color="off")

# --- Charts ---------------------------------------------------------------------
left, right = st.columns(2)
with left:
    by_brand = brand_summary(shown).sort_values("avg_price")
    fig = px.bar(by_brand, x="avg_price", y="brand", orientation="h",
                 hover_data=["products", "min_price", "avg_rating"],
                 color_discrete_sequence=[PINK],
                 labels={"avg_price": "Average price ($)", "brand": ""},
                 title=f"Average {product_type.lower()} price by brand")
    st.plotly_chart(fig, key="price_by_brand")

with right:
    rated = shown.dropna(subset=["rating"])
    if rated.empty:
        st.info("None of these products has a rating.")
    else:
        fig = px.scatter(rated, x="price", y="rating", color="brand",
                         hover_name="name",
                         color_discrete_sequence=PINKS_AND_PURPLES,
                         labels={"price": "Price ($)", "rating": "Rating (0-5)"},
                         title="Price vs. rating: top left is the best deal")
        st.plotly_chart(fig, key="price_vs_rating")

st.subheader(f"The 10 cheapest: {product_type.lower()}")
st.dataframe(
    shown.nsmallest(10, "price")[["brand", "name", "price", "rating",
                                  "shade_count", "tags", "shop_link"]],
    hide_index=True,
    column_config={"shop_link": st.column_config.LinkColumn(
        "Shop", display_text="Find it")},
)

type_tags = tags[tags["product_type"] == product_type]
if not type_tags.empty:
    label_counts = type_tags["tag"].value_counts().head(10).reset_index()
    fig = px.bar(label_counts, x="tag", y="count",
                 color_discrete_sequence=[PURPLE],
                 labels={"tag": "", "count": "Products"},
                 title=f"Most common labels on {product_type.lower()}")
    st.plotly_chart(fig, key="labels")