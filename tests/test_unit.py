"""Unit tests — each cleaning function on small inputs you can check by hand."""

import pandas as pd

from transform import (
    brand_summary,
    clean_price,
    clean_products,
    clean_tags,
    clean_text,
    shop_link,
    tags_table,
)

RAW = [
    {"id": 1, "brand": "maybelline", "name": "Lip Colour&trade;  ",
     "price": "12.99", "currency": None, "rating": 4.5, "product_type": "lipstick",
     "tag_list": ["Vegan", "Natural"], "product_colors": [{}, {}],
     "product_link": "a"},
    {"id": 2, "brand": "nyx", "name": "Lip Pencil", "price": "0.0",
     "currency": "USD", "rating": None, "product_type": "lip_liner",
     "tag_list": [], "product_colors": [], "product_link": "b"},
    {"id": 3, "brand": None, "name": "No Brand", "price": "5.00",
     "currency": None, "rating": None, "product_type": "lipstick",
     "tag_list": [], "product_colors": [], "product_link": "c"},
    {"id": 4, "brand": "nyx", "name": "Lipstick", "price": "6.50",
     "currency": None, "rating": "3.0", "product_type": "lipstick",
     "tag_list": ["cruelty free "], "product_colors": None, "product_link": "d"},
]


def test_clean_text():
    assert clean_text("All About Shadow&trade; Quad") == "All About Shadow™ Quad"
    assert clean_text("  too   many spaces ") == "too many spaces"
    assert clean_text(None) == ""


def test_clean_price():
    prices = clean_price(pd.Series(["12.99", "0.0", "abc", None]))
    assert prices[0] == 12.99
    assert prices[1:].isna().all()     # $0.00, text and missing all become NaN


def test_clean_tags():
    assert clean_tags(["Vegan", " cruelty free "]) == ["vegan", "cruelty free"]
    assert clean_tags(None) == []


def test_clean_products():
    products = clean_products(RAW)
    assert len(products) == 3                          # the product with no brand is gone
    assert products.loc[0, "brand"] == "Maybelline"
    assert products.loc[0, "name"] == "Lip Colour™"
    assert products.loc[0, "shade_count"] == 2
    assert products.loc[0, "vegan"]
    assert pd.isna(products.loc[1, "price"])           # $0.00 is not free
    assert products.loc[1, "product_type"] == "Lip Liner"
    assert products.loc[2, "cruelty_free"]


def test_tags_table():
    tags = tags_table(clean_products(RAW))
    assert list(tags["tag"]) == ["vegan", "natural", "cruelty free"]


def test_brand_summary():
    summary = brand_summary(clean_products(RAW))
    nyx_lipstick = summary[(summary["brand"] == "Nyx")
                           & (summary["product_type"] == "Lipstick")]
    assert nyx_lipstick["avg_price"].item() == 6.5
    assert len(summary) == 3


def test_shop_link():
    link = shop_link("Maybelline", "Lip Colour™")
    assert link.startswith("https://www.google.com/search?tbm=shop&q=")
    assert "Maybelline+Lip+Colour" in link      # spaces become +
    assert " " not in link