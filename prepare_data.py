"""Convert the downloaded Excel file to the CSV used by the SQL and build scripts."""
from pathlib import Path
import pandas as pd

data = Path(__file__).resolve().parent / "data"
pd.read_excel(data / "Online Retail.xlsx").to_csv(data / "online_retail.csv", index=False)
