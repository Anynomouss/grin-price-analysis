# -*- coding: utf-8 -*-
"""
Grin Price analyzer - Part 1: Download grin price data using Coingecko API

INSTALL DEPENDENCIES:
    Windows: pip install pycoingeck
    Linux: pip3 install pycoingeck
RUN SCRIPT:
    Windows: python 1_ grin-price_download_data.py
    Linux: python3 1_ grin-price_download_data.py
"""



import os
import csv
from pycoingecko import CoinGeckoAPI
from datetime import datetime, timedelta

# Start time Grin price data (2017, 1, 17)

current_day = datetime.now().day
current_month = datetime.now().month
current_year = datetime.now().year


# Settings
currency = 'usd'
coin_id = 'grin'
csv_file = 'grin_price_data.csv'

cg = CoinGeckoAPI()

def get_last_timestamp():
    """Return the last timestamp in the CSV file, or None if file doesn't exist."""
    if not os.path.exists(csv_file):
        return None
    with open(csv_file, 'r') as f:
        reader = csv.reader(f)
        rows = list(reader)
        if len(rows) <= 1:  # Only header or empty
            return None
        last_row = rows[-1]
        return int(last_row[0]) // 1000  # Convert ms to seconds

def save_to_csv(data):
    """Append new price data to CSV file."""
    file_exists = os.path.exists(csv_file)
    with open(csv_file, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['timestamp_ms', 'price_usd'])  # Header
        for timestamp, price in data:
            writer.writerow([timestamp, price])

def download_grin_data():
    # Determine start time
    last_timestamp = get_last_timestamp()
    if last_timestamp:
        start_timestamp = last_timestamp + 1
    else:

        # Current date and time
        today = datetime.now()
        # 365 days ago
        start_date = today - timedelta(days=365)
        # Convert to timestamp in milliseconds
        start_timestamp = int(datetime.timestamp(start_date))



    # End time = now
    end_timestamp = int(datetime.now().timestamp())

    if start_timestamp >= end_timestamp:
        print("✅ No new data to download.")
        return
    else:
        # Download Grin price data for the given range
        grin_prices = cg.get_coin_market_chart_range_by_id(
            id="grin",
            vs_currency=currency,
            from_timestamp=start_timestamp,
            to_timestamp=end_timestamp
        )

        # Extract the 'prices' list from the response
        new_data = grin_prices.get('prices', [])

        # Save to CSV if data exists
        if new_data:
            save_to_csv(new_data)
            print(f"✅ Added {len(new_data)} new rows to {csv_file}.")
        else:
            print("⚠️ No new price data returned.")


if __name__ == "__main__":
    
    download_grin_data()