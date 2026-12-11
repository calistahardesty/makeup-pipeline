# v2: cache the download, turn text into numbers, look inside the nested lists
import json
import os

import pandas as pd
import requests

URL = "https://makeup-api.herokuapp.com/api/v1/products.json"
CACHE_FILE = "cache/products.json"

# Only call the API if we haven't saved the data yet
if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE) as f:
        products = json.load(f)
    print("Loaded from cache")
else:
    response = requests.get(URL, timeout=60)
    response.raise_for_status()
    products = response.json()
    with open(CACHE_FILE, "w") as f:
        json.dump(products, f)
    print("Downloaded from the API")

df = pd.DataFrame(products)

# price and rating are text: turn them into numbers (bad values become NaN)
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
print(df["price"].describe())

# product_colors is a list of shades inside each product: count them
df["shade_count"] = df["product_colors"].apply(len)
print(df[["brand", "name", "shade_count"]].sort_values("shade_count").tail())

# tag_list is a list too: explode makes one row per tag
tags = df.explode("tag_list")
print(tags["tag_list"].value_counts().head(15))

# a first look at price by product type
print(df.groupby("product_type")["price"].mean().round(2).sort_values())