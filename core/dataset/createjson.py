import json
from datetime import datetime, timedelta
import random

# List of companies and symbols
companies = [
    {"symbol": "AFDS", "company_name": "Afdis Distillers Limited", "base_price": 245},
    {"symbol": "ASUN", "company_name": "African Sun Limited", "base_price": 28},
    {"symbol": "ARTD", "company_name": "Amalgamated Regional Trading Holdings", "base_price": 13},
    {"symbol": "ARIS", "company_name": "Ariston Holdings Limited", "base_price": 4.75},
    {"symbol": "AXIA", "company_name": "Axia Corporation Limited", "base_price": 95},
    {"symbol": "BAT", "company_name": "British American Tobacco Zimbabwe", "base_price": 1250},
    {"symbol": "CBZ", "company_name": "CBZ Holdings Limited", "base_price": 85.5},
    {"symbol": "DAWN", "company_name": "Dawn Properties Limited", "base_price": 1.8},
    {"symbol": "DLTA", "company_name": "Delta Corporation Limited", "base_price": 680},
    {"symbol": "ECON", "company_name": "Ecobank Zimbabwe Limited", "base_price": 12.3},
    {"symbol": "EDGR", "company_name": "Edgars Stores Limited", "base_price": 22.5},
    {"symbol": "FBC", "company_name": "FBC Holdings Limited", "base_price": 45.2},
    {"symbol": "FML", "company_name": "First Mutual Holdings Limited", "base_price": 18.7},
    {"symbol": "GBH", "company_name": "General Beltings Holdings Limited", "base_price": 3.2},
    {"symbol": "HIPO", "company_name": "Hippo Valley Estates Limited", "base_price": 420},
    {"symbol": "INN", "company_name": "Innscor Africa Limited", "base_price": 320},
    {"symbol": "NMB", "company_name": "NMBZ Holdings Limited", "base_price": 28.5},
    {"symbol": "NTS", "company_name": "National Tyre Services Limited", "base_price": 8.9},
    {"symbol": "OKZ", "company_name": "OK Zimbabwe Limited", "base_price": 35.2},
    {"symbol": "RIO", "company_name": "RioZim Limited", "base_price": 65},
    {"symbol": "SEED", "company_name": "Seed Co International Limited", "base_price": 75},
    {"symbol": "TANG", "company_name": "Tanganda Tea Company Limited", "base_price": 180},
    {"symbol": "TRUW", "company_name": "Truworths Limited", "base_price": 5.4},
    {"symbol": "WILD", "company_name": "Willdale Limited", "base_price": 2.1},
    {"symbol": "ZBFH", "company_name": "ZB Financial Holdings Limited", "base_price": 32.8}
]

# Date range
start_date = datetime(2025, 7, 1)
end_date = datetime(2025, 9, 30)
delta = timedelta(days=1)

all_data = []

current_date = start_date
while current_date <= end_date:
    day_entry = {"date": current_date.strftime("%Y-%m-%d"), "stocks": []}
    for company in companies:
        # Random daily price variation +-2%
        price = round(company["base_price"] * (1 + random.uniform(-0.02, 0.02)), 2)
        # Random volume between 0.5x and 1.5x of a base volume (or for small companies, smaller)
        base_volume = random.randint(1000, 200000)
        volume = random.randint(int(base_volume*0.5), int(base_volume*1.5))
        day_entry["stocks"].append({
            "symbol": company["symbol"],
            "company_name": company["company_name"],
            "price": price,
            "volume": volume
        })
    all_data.append(day_entry)
    current_date += delta

# Save to JSON
with open("market_data_full.json", "w", encoding="utf-8") as f:
    json.dump(all_data, f, indent=2)

print("Generated market_data_full.json with historical prices for 3 months!")
