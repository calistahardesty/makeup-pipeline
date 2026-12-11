# v1: first look at the Makeup API - just get the data and see what's there
import requests
import pandas as pd

url = "https://makeup-api.herokuapp.com/api/v1/products.json"
response = requests.get(url)
products = response.json()

df = pd.DataFrame(products)
print(df.shape)
print(df.columns.tolist())
print(df[["brand", "name", "price", "rating", "product_type"]].head(10))
print(df["price"].describe())