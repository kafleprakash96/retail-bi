#!/usr/bin/env python3
"""
Generate a realistic declining sales dataset with 6000+ rows
matching the structure of walmart_retail_sales.csv but showing declining trend
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

print("="*60)
print("GENERATING DECLINING SALES DATASET")
print("="*60)

# Set random seed for reproducibility
np.random.seed(42)

# Configuration
num_stores = 45  # Same as original
start_date = datetime(2020, 1, 10)
end_date = datetime(2022, 12, 10)
weeks = pd.date_range(start=start_date, end=end_date, freq='W')

print(f"\nConfiguration:")
print(f"  Stores: {num_stores}")
print(f"  Date Range: {start_date.date()} to {end_date.date()}")
print(f"  Weeks: {len(weeks)}")
print(f"  Expected Rows: {num_stores * len(weeks)}")

data = []
week_count = 0

for store in range(1, num_stores + 1):
    # Base sales varies by store (higher numbered stores sell less)
    base_sales = 2900000 - (store * 18000)
    
    for week_idx, date in enumerate(weeks):
        week_count += 1
        
        # Calculate DECLINING trend (starts high, drops ~60% by end)
        # Using exponential decay for realistic decline
        decline_factor = 1.0 - (week_idx / len(weeks)) * 0.62
        
        # Add seasonality (retail patterns)
        month = date.month
        seasonal_multiplier = 1.0
        if month in [11, 12]:  # Holiday season (Black Friday, Christmas)
            seasonal_multiplier = 1.18
        elif month in [1, 2]:  # Post-holiday slump
            seasonal_multiplier = 0.88
        elif month in [7, 8]:  # Back-to-school
            seasonal_multiplier = 1.05
        elif month in [3, 4]:  # Spring
            seasonal_multiplier = 0.95
        
        # Calculate weekly sales with decline
        weekly_sales = base_sales * decline_factor * seasonal_multiplier
        
        # Add realistic random variation (+/- 12%)
        weekly_sales *= (1 + np.random.uniform(-0.12, 0.12))
        
        # Holiday flag (approximately 7% of weeks - matches original)
        is_holiday = 1 if month in [11, 12] and date.day > 20 else 0
        is_holiday = is_holiday or (np.random.random() < 0.05)  # Random holidays
        
        if is_holiday:
            weekly_sales *= 1.10  # 10% holiday boost
        
        # Temperature varies by season (realistic US retail patterns)
        if month in [12, 1, 2]:  # Winter
            temp = np.random.uniform(32, 52)
        elif month in [3, 4, 5]:  # Spring
            temp = np.random.uniform(48, 72)
        elif month in [6, 7, 8]:  # Summer
            temp = np.random.uniform(68, 95)
        else:  # Fall
            temp = np.random.uniform(45, 75)
        
        # Economic factors WORSEN over time (contributing to decline)
        # Fuel prices increase
        fuel_price = 2.55 + (week_idx / len(weeks)) * 0.65 + np.random.uniform(-0.05, 0.05)
        
        # CPI increases (inflation)
        cpi = 211.0 + (week_idx / len(weeks)) * 6.5 + np.random.uniform(-1, 1)
        
        # Unemployment increases (economic downturn)
        unemployment = 8.0 + (week_idx / len(weeks)) * 3.0 + np.random.uniform(-0.2, 0.2)
        
        # INVENTORY PROBLEMS increase as sales decline (root cause)
        # Stockout events increase (poor demand forecasting)
        stockout_events = max(0, int(2 + (week_idx / len(weeks)) * 22 + np.random.randint(-2, 3)))
        
        # Overstock items increase (inventory mismanagement)
        overstock_items = max(5, int(15 + (week_idx / len(weeks)) * 55 + np.random.randint(-5, 8)))
        
        data.append({
            'Store': store,
            'Date': date.strftime('%Y-%m-%d'),
            'Weekly_Sales': round(max(weekly_sales, 100000), 2),  # Minimum floor
            'Holiday_Flag': int(is_holiday),
            'Temperature': round(temp, 2),
            'Fuel_Price': round(max(fuel_price, 2.50), 3),
            'CPI': round(cpi, 4),
            'Unemployment': round(max(unemployment, 7.5), 3),
            'Stockout_Events': stockout_events,
            'Overstock_Items': overstock_items
        })

# Create DataFrame
df = pd.DataFrame(data)

# Analysis
print(f"\n" + "="*60)
print("DATASET ANALYSIS")
print("="*60)
print(f"Total Rows Generated: {len(df):,}")
print(f"Unique Stores: {df['Store'].nunique()}")
print(f"Date Range: {df['Date'].min()} to {df['Date'].max()}")
print(f"\nSALES STATISTICS:")
print(f"  Overall Mean: ${df['Weekly_Sales'].mean():,.2f}")
print(f"  Overall Min: ${df['Weekly_Sales'].min():,.2f}")
print(f"  Overall Max: ${df['Weekly_Sales'].max():,.2f}")
print(f"  Standard Deviation: ${df['Weekly_Sales'].std():,.2f}")

# Trend analysis
first_quarter = df.head(int(len(df) * 0.25))
last_quarter = df.tail(int(len(df) * 0.25))

print(f"\nTREND ANALYSIS:")
print(f"  First Quarter Avg Sales: ${first_quarter['Weekly_Sales'].mean():,.2f}")
print(f"  Last Quarter Avg Sales: ${last_quarter['Weekly_Sales'].mean():,.2f}")
decline_pct = ((last_quarter['Weekly_Sales'].mean() - first_quarter['Weekly_Sales'].mean()) / first_quarter['Weekly_Sales'].mean()) * 100
print(f"  Overall Decline: {abs(decline_pct):.1f}%")

print(f"\nINVENTORY PROBLEMS:")
print(f"  Avg Stockout Events (Start): {first_quarter['Stockout_Events'].mean():.1f}")
print(f"  Avg Stockout Events (End): {last_quarter['Stockout_Events'].mean():.1f}")
print(f"  Avg Overstock Items (Start): {first_quarter['Overstock_Items'].mean():.1f}")
print(f"  Avg Overstock Items (End): {last_quarter['Overstock_Items'].mean():.1f}")

print(f"\nECONOMIC FACTORS:")
print(f"  Unemployment: {df['Unemployment'].min():.1f}% → {df['Unemployment'].max():.1f}%")
print(f"  Fuel Price: ${df['Fuel_Price'].min():.2f} → ${df['Fuel_Price'].max():.2f}")
print(f"  CPI: {df['CPI'].min():.2f} → {df['CPI'].max():.2f}")

# Save to CSV
output_file = 'walmart_retail_declining_sales_6k.csv'
df.to_csv(output_file, index=False)
print(f"\n" + "="*60)
print(f"SUCCESS: File saved as '{output_file}'")
print(f"="*60)
print(f"\nYou can now upload this file to the Django application!")
print(f"Expected log entries: {len(df):,} rows across {df['Store'].nunique()} stores\n")

