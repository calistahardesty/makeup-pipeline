"""
transform.py — turn the raw API products into clean tables.

What v1 and v2 showed was wrong with the raw data, and what fixes it here:

- price and rating are text            -> pd.to_numeric(errors="coerce")
- some prices are $0.00                -> treated as missing, not free
- names contain web codes like &trade; -> html.unescape
- brand names are lowercase            -> title case, extra spaces removed
- product_colors is a list per product -> counted into shade_count
- tag_list is a list with mixed case   -> lowercased, then exploded (one row per tag)
- product_link is from 2016-17, many dead -> shop_link, a shopping search we build
"""

import html
from urllib.parse import quote_plus

import pandas as pd

PRODUCT_COLUMNS = ["product_id", "brand", "name", "product_type", "price",
                   "currency", "rating", "shade_count", "tags", "vegan",
                   "cruelty_free", "natural", "product_link", "shop_link"]

SHOP_SEARCH = "https://www.google.com/search?tbm=shop&q="


def clean_text(value) -> str:
    """Readable text: web codes decoded, extra spaces removed. Not text -> ""."""
    if not isinstance(value, str):
        return ""
    return " ".join(html.unescape(value).split())


def clean_price(prices: pd.Series) -> pd.Series:
    """Prices as numbers. Text that is not a number, and $0.00, become missing."""
    numbers = pd.to_numeric(prices, errors="coerce")
    return numbers.where(numbers > 0)


def clean_tags(tags) -> list[str]:
    """A product's tags, lowercased and trimmed, so "Vegan" and "vegan " match."""
    if not isinstance(tags, list):
        return []
    return [clean_text(tag).lower() for tag in tags if clean_text(tag)]


def shop_link(brand: str, name: str) -> str:
    """A Google Shopping search for the product. The API's own product links are
    from 2016-17 and many no longer work; a search always does."""
    return SHOP_SEARCH + quote_plus(f"{brand} {name}")


def clean_products(raw: list[dict]) -> pd.DataFrame:
    """One clean row per product, with the columns in PRODUCT_COLUMNS.

    Products with no brand or no product type are left out: a shopper can't
    compare them with anything.
    """
    df = pd.DataFrame(raw)
    products = pd.DataFrame({
        "product_id": df["id"],
        "brand": df["brand"].apply(clean_text).str.title(),
        "name": df["name"].apply(clean_text),
        "product_type": (df["product_type"].apply(clean_text)
                         .str.replace("_", " ").str.title()),
        "price": clean_price(df["price"]),
        "currency": df["currency"],
        "rating": pd.to_numeric(df["rating"], errors="coerce"),
        "shade_count": df["product_colors"].apply(
            lambda shades: len(shades) if isinstance(shades, list) else 0),
        "tags": df["tag_list"].apply(clean_tags),
        "product_link": df["product_link"],
    })
    products["vegan"] = products["tags"].apply(lambda tags: "vegan" in tags)
    products["cruelty_free"] = products["tags"].apply(
        lambda tags: "cruelty free" in tags)
    products["natural"] = products["tags"].apply(lambda tags: "natural" in tags)
    products["shop_link"] = products.apply(
        lambda row: shop_link(row["brand"], row["name"]), axis=1)

    keep = (products["brand"] != "") & (products["product_type"] != "")
    return products.loc[keep, PRODUCT_COLUMNS].reset_index(drop=True)


def tags_table(products: pd.DataFrame) -> pd.DataFrame:
    """Long format: one row per (product, tag). Products with no tags drop out."""
    long = products[["product_id", "brand", "product_type", "tags"]].explode("tags")
    return (long.dropna(subset=["tags"])
            .rename(columns={"tags": "tag"})
            .reset_index(drop=True))


def brand_summary(products: pd.DataFrame) -> pd.DataFrame:
    """One row per (brand, product type): how many products, prices, rating, shades."""
    return (products.groupby(["brand", "product_type"])
            .agg(products=("product_id", "count"),
                 avg_price=("price", "mean"),
                 min_price=("price", "min"),
                 avg_rating=("rating", "mean"),
                 shades=("shade_count", "sum"))
            .round(2)
            .reset_index())


def price_pivot(products: pd.DataFrame) -> pd.DataFrame:
    """Median price with brands down the side and product types across the top."""
    return products.pivot_table(index="brand", columns="product_type",
                                values="price", aggfunc="median").round(2)