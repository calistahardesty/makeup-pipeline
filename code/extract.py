"""
extract.py — get the raw product data from the Makeup API.

The API is free and needs no key. It is also slow and old (it runs on Heroku),
so we download it once and keep a copy in cache/. Every later run reads the copy,
which is faster and still works if the API is down.
"""

import json
import os

import requests

API_URL = "https://makeup-api.herokuapp.com/api/v1/products.json"
RAW_FILE = "cache/products.json"


def download_products(url: str = API_URL, timeout: int = 60) -> list[dict]:
    """Call the API once and return its list of products.

    Raises requests.RequestException if the API cannot be reached or answers
    with an error status (4xx/5xx), so the problem shows up here, not later.
    """
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    products = response.json()
    if not isinstance(products, list):
        raise ValueError("The API did not return a list of products.")
    return products


def get_products(cache_file: str = RAW_FILE, refresh: bool = False) -> list[dict]:
    """The raw products: from the cache file if we have it, otherwise the API.

    refresh=True downloads again even when the cache exists. If the download
    fails but an older cache exists, the old copy is used instead of crashing.
    """
    if os.path.exists(cache_file) and not refresh:
        with open(cache_file) as f:
            return json.load(f)

    try:
        products = download_products()
    except (requests.RequestException, ValueError) as error:
        if os.path.exists(cache_file):
            print(f"Download failed ({error}); using the saved copy instead.")
            with open(cache_file) as f:
                return json.load(f)
        raise RuntimeError(
            f"Could not download products from {API_URL}: {error}"
        ) from error

    os.makedirs(os.path.dirname(cache_file), exist_ok=True)
    with open(cache_file, "w") as f:
        json.dump(products, f)
    return products