-- Run from this folder: sqlite3 rfm.db
.mode csv
.import data/online_retail.csv sales
.mode column
.headers on
