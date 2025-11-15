"""
Comprehensive Retail Dataset Generator
Creates 6000 rows of realistic retail data addressing:
1. Sales Decline: Poor demand forecasting, ineffective promotions, competition
2. Inventory Mismanagement: Overstocking, stockouts, misaligned inventory
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Configuration
NUM_ROWS = 6000
NUM_STORES = 20
NUM_PRODUCTS = 50
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024, 12, 31)

# Store types with different performance characteristics
STORE_TYPES = {
    'Urban': {'base_sales': 1000, 'variability': 0.3, 'competition_impact': 0.4},
    'Suburban': {'base_sales': 750, 'variability': 0.25, 'competition_impact': 0.3},
    'Rural': {'base_sales': 500, 'variability': 0.2, 'competition_impact': 0.2}
}

# Product categories with different demand patterns
PRODUCT_CATEGORIES = {
    'Electronics': {'margin': 0.25, 'demand_volatility': 0.4, 'seasonal_factor': 1.2},
    'Clothing': {'margin': 0.40, 'demand_volatility': 0.5, 'seasonal_factor': 1.5},
    'Food & Beverage': {'margin': 0.15, 'demand_volatility': 0.2, 'seasonal_factor': 1.1},
    'Home & Garden': {'margin': 0.30, 'demand_volatility': 0.35, 'seasonal_factor': 1.3},
    'Sports & Outdoors': {'margin': 0.35, 'demand_volatility': 0.45, 'seasonal_factor': 1.4},
    'Health & Beauty': {'margin': 0.28, 'demand_volatility': 0.25, 'seasonal_factor': 1.0}
}

# Promotion types and their effectiveness
PROMOTION_TYPES = {
    'No Promotion': 1.0,
    'BOGO': 1.8,  # Buy One Get One
    '20% Off': 1.4,
    '30% Off': 1.6,
    'Clearance': 1.3,
    'Bundle Deal': 1.5,
    'Flash Sale': 1.7
}

def generate_date_range():
    """Generate random dates with higher density on weekends and holidays"""
    dates = []
    current_date = START_DATE
    
    # Create date distribution
    while current_date <= END_DATE:
        # Higher probability for weekends
        if current_date.weekday() in [5, 6]:  # Saturday, Sunday
            dates.extend([current_date] * 5)
        else:
            dates.extend([current_date] * 3)
        current_date += timedelta(days=1)
    
    return dates

def is_holiday_season(date):
    """Check if date is in holiday season"""
    month = date.month
    # Black Friday, Christmas, New Year
    if month in [11, 12]:
        return True
    # Back to school
    if month in [8, 9]:
        return True
    return False

def calculate_fuel_price(date):
    """Generate realistic fuel prices with trends"""
    base_price = 3.50
    # Add trend and seasonality
    days_from_start = (date - START_DATE).days
    trend = 0.0005 * days_from_start  # Gradual increase
    seasonal = 0.3 * np.sin(2 * np.pi * date.month / 12)  # Seasonal variation
    noise = np.random.normal(0, 0.15)
    return round(base_price + trend + seasonal + noise, 2)

def calculate_unemployment_rate(date):
    """Generate unemployment rate with economic trends"""
    base_rate = 5.0
    # Add economic cycle
    days_from_start = (date - START_DATE).days
    cycle = 1.5 * np.sin(2 * np.pi * days_from_start / 365)
    noise = np.random.normal(0, 0.3)
    return round(max(3.0, min(8.0, base_rate + cycle + noise)), 1)

def calculate_cpi(date):
    """Calculate Consumer Price Index (inflation indicator)"""
    base_cpi = 280
    days_from_start = (date - START_DATE).days
    # Gradual inflation
    inflation = 0.01 * days_from_start
    return round(base_cpi + inflation, 2)

def generate_store_data():
    """Generate store information"""
    stores = []
    for i in range(1, NUM_STORES + 1):
        store_type = random.choice(list(STORE_TYPES.keys()))
        stores.append({
            'store_id': i,
            'store_type': store_type,
            'size_sq_ft': np.random.randint(50000, 150000),
            'competition_nearby': np.random.choice([0, 1, 2, 3], p=[0.3, 0.4, 0.2, 0.1]),
            'location_rating': round(np.random.uniform(3.0, 5.0), 1)
        })
    return stores

def generate_product_data():
    """Generate product information"""
    products = []
    for i in range(1, NUM_PRODUCTS + 1):
        category = random.choice(list(PRODUCT_CATEGORIES.keys()))
        category_info = PRODUCT_CATEGORIES[category]
        unit_cost = round(np.random.uniform(10, 500), 2)
        
        products.append({
            'product_id': i,
            'category': category,
            'unit_cost': unit_cost,
            'unit_price': round(unit_cost / (1 - category_info['margin']), 2),
            'demand_volatility': category_info['demand_volatility'],
            'seasonal_factor': category_info['seasonal_factor']
        })
    return products

def calculate_forecast_accuracy(actual_demand, volatility):
    """Simulate demand forecasting with varying accuracy"""
    # Higher volatility = worse forecast accuracy
    forecast_error = np.random.normal(0, volatility * 0.5)
    forecast = actual_demand * (1 + forecast_error)
    accuracy = 1 - abs(actual_demand - forecast) / actual_demand if actual_demand > 0 else 0
    return round(max(0.4, min(0.98, accuracy)), 3)

def calculate_inventory_metrics(demand, forecast_accuracy, store_efficiency):
    """Calculate inventory levels and stock situations"""
    # Base inventory on demand with some buffer
    optimal_stock = demand * 1.2
    
    # Poor forecasting leads to inventory issues
    if forecast_accuracy < 0.7:
        if np.random.random() < 0.4:
            # Stockout scenario
            stock_level = demand * np.random.uniform(0.5, 0.9)
            stock_status = 'Stockout'
        else:
            # Overstock scenario
            stock_level = demand * np.random.uniform(2.0, 4.0)
            stock_status = 'Overstock'
    else:
        # Good forecasting = better inventory management
        stock_level = demand * np.random.uniform(1.0, 1.5)
        stock_status = 'Optimal' if abs(stock_level - optimal_stock) / optimal_stock < 0.2 else 'Normal'
    
    # Calculate inventory costs
    holding_cost_rate = 0.20  # 20% annual holding cost
    daily_holding_cost = (stock_level * 10 * holding_cost_rate) / 365  # Assuming avg item cost $10
    
    # Stockout cost (lost sales)
    stockout_units = max(0, demand - stock_level)
    stockout_cost = stockout_units * 15  # Lost profit per unit
    
    return {
        'stock_level': round(stock_level, 0),
        'optimal_stock': round(optimal_stock, 0),
        'stock_status': stock_status,
        'holding_cost': round(daily_holding_cost, 2),
        'stockout_cost': round(stockout_cost, 2)
    }

def generate_retail_data():
    """Generate comprehensive retail dataset"""
    stores = generate_store_data()
    products = generate_product_data()
    date_pool = generate_date_range()
    
    data = []
    
    for _ in range(NUM_ROWS):
        # Random selections
        date = random.choice(date_pool)
        store = random.choice(stores)
        product = random.choice(products)
        promotion = random.choice(list(PROMOTION_TYPES.keys()))
        
        # Date features
        week_of_year = date.isocalendar()[1]
        is_weekend = 1 if date.weekday() in [5, 6] else 0
        is_holiday = 1 if is_holiday_season(date) else 0
        
        # Economic indicators
        fuel_price = calculate_fuel_price(date)
        unemployment = calculate_unemployment_rate(date)
        cpi = calculate_cpi(date)
        
        # Store characteristics
        store_type_info = STORE_TYPES[store['store_type']]
        competition_impact = 1 - (store['competition_nearby'] * 0.1)
        
        # Calculate base demand
        base_demand = store_type_info['base_sales'] / NUM_PRODUCTS
        
        # Apply various factors
        seasonal_multiplier = 1.0
        if is_holiday:
            seasonal_multiplier = product['seasonal_factor']
        
        # Weekend effect
        weekend_multiplier = 1.2 if is_weekend else 1.0
        
        # Economic impact (higher unemployment and fuel prices reduce demand)
        economic_impact = max(0.7, 1 - (unemployment - 5.0) * 0.05 - (fuel_price - 3.5) * 0.1)
        
        # Competition impact
        competition_multiplier = competition_impact
        
        # Promotion effectiveness
        promo_multiplier = PROMOTION_TYPES[promotion]
        
        # Calculate actual demand
        actual_demand = base_demand * seasonal_multiplier * weekend_multiplier * economic_impact * competition_multiplier * promo_multiplier
        
        # Add random noise
        actual_demand *= np.random.uniform(0.8, 1.2)
        actual_demand = max(0, actual_demand)
        
        # Forecast accuracy
        forecast_accuracy = calculate_forecast_accuracy(actual_demand, product['demand_volatility'])
        
        # Calculate inventory metrics
        inventory = calculate_inventory_metrics(
            actual_demand, 
            forecast_accuracy, 
            store['location_rating'] / 5.0
        )
        
        # Calculate sales (limited by stock availability)
        actual_sales = min(actual_demand, inventory['stock_level'])
        
        # Financial metrics
        revenue = actual_sales * product['unit_price']
        cost = actual_sales * product['unit_cost']
        profit = revenue - cost - inventory['holding_cost'] - inventory['stockout_cost']
        profit_margin = (profit / revenue * 100) if revenue > 0 else 0
        
        # Sales performance vs forecast
        forecasted_sales = actual_sales / forecast_accuracy if forecast_accuracy > 0 else actual_sales
        sales_variance = ((actual_sales - forecasted_sales) / forecasted_sales * 100) if forecasted_sales > 0 else 0
        
        # Create record
        record = {
            # Date information
            'Date': date.strftime('%Y-%m-%d'),
            'Week': week_of_year,
            'Month': date.month,
            'Quarter': (date.month - 1) // 3 + 1,
            'Year': date.year,
            'Is_Weekend': is_weekend,
            'Is_Holiday_Season': is_holiday,
            
            # Store information
            'Store_ID': store['store_id'],
            'Store_Type': store['store_type'],
            'Store_Size_SqFt': store['size_sq_ft'],
            'Competition_Nearby': store['competition_nearby'],
            'Location_Rating': store['location_rating'],
            
            # Product information
            'Product_ID': product['product_id'],
            'Category': product['category'],
            'Unit_Cost': product['unit_cost'],
            'Unit_Price': product['unit_price'],
            
            # Economic indicators
            'Fuel_Price': fuel_price,
            'Unemployment_Rate': unemployment,
            'CPI': cpi,
            
            # Promotion
            'Promotion_Type': promotion,
            'Promotion_Multiplier': PROMOTION_TYPES[promotion],
            
            # Demand and forecast
            'Forecasted_Demand': round(forecasted_sales, 2),
            'Actual_Demand': round(actual_demand, 2),
            'Forecast_Accuracy': forecast_accuracy,
            'Demand_Volatility': product['demand_volatility'],
            
            # Inventory metrics
            'Stock_Level': int(inventory['stock_level']),
            'Optimal_Stock': int(inventory['optimal_stock']),
            'Stock_Status': inventory['stock_status'],
            'Holding_Cost': inventory['holding_cost'],
            'Stockout_Units': round(max(0, actual_demand - inventory['stock_level']), 2),
            'Stockout_Cost': inventory['stockout_cost'],
            
            # Sales and financial
            'Actual_Sales': round(actual_sales, 2),
            'Revenue': round(revenue, 2),
            'Cost': round(cost, 2),
            'Profit': round(profit, 2),
            'Profit_Margin': round(profit_margin, 2),
            'Sales_Variance_Pct': round(sales_variance, 2),
            
            # Performance indicators
            'Lost_Sales': round(max(0, actual_demand - actual_sales), 2),
            'Inventory_Turnover': round(actual_sales / inventory['stock_level'], 3) if inventory['stock_level'] > 0 else 0,
            'Stock_To_Sales_Ratio': round(inventory['stock_level'] / actual_sales, 2) if actual_sales > 0 else 0
        }
        
        data.append(record)
    
    return pd.DataFrame(data)

def main():
    """Generate and save the dataset"""
    print("Generating comprehensive retail dataset...")
    print(f"Rows: {NUM_ROWS}")
    print(f"Stores: {NUM_STORES}")
    print(f"Products: {NUM_PRODUCTS}")
    print(f"Date Range: {START_DATE.date()} to {END_DATE.date()}")
    print("-" * 60)
    
    df = generate_retail_data()
    
    # Sort by date and store
    df = df.sort_values(['Date', 'Store_ID', 'Product_ID']).reset_index(drop=True)
    
    # Save to CSV
    output_file = 'comprehensive_retail_data_6000.csv'
    df.to_csv(output_file, index=False)
    
    print(f"\n✓ Dataset generated successfully!")
    print(f"✓ Saved to: {output_file}")
    print(f"✓ Total rows: {len(df)}")
    print(f"✓ Total columns: {len(df.columns)}")
    print("\n" + "=" * 60)
    
    # Display summary statistics
    print("\nDATASET SUMMARY:")
    print("=" * 60)
    
    print("\n1. SALES PERFORMANCE:")
    print(f"   Total Revenue: ${df['Revenue'].sum():,.2f}")
    print(f"   Total Profit: ${df['Profit'].sum():,.2f}")
    print(f"   Average Profit Margin: {df['Profit_Margin'].mean():.2f}%")
    print(f"   Lost Sales (Units): {df['Lost_Sales'].sum():,.2f}")
    
    print("\n2. INVENTORY ISSUES:")
    stockout_count = len(df[df['Stock_Status'] == 'Stockout'])
    overstock_count = len(df[df['Stock_Status'] == 'Overstock'])
    print(f"   Stockout Incidents: {stockout_count} ({stockout_count/len(df)*100:.1f}%)")
    print(f"   Overstock Incidents: {overstock_count} ({overstock_count/len(df)*100:.1f}%)")
    print(f"   Total Holding Costs: ${df['Holding_Cost'].sum():,.2f}")
    print(f"   Total Stockout Costs: ${df['Stockout_Cost'].sum():,.2f}")
    
    print("\n3. FORECASTING ACCURACY:")
    print(f"   Average Forecast Accuracy: {df['Forecast_Accuracy'].mean():.2%}")
    print(f"   Poor Forecasts (<70%): {len(df[df['Forecast_Accuracy'] < 0.7])} ({len(df[df['Forecast_Accuracy'] < 0.7])/len(df)*100:.1f}%)")
    
    print("\n4. PROMOTION EFFECTIVENESS:")
    promo_analysis = df.groupby('Promotion_Type').agg({
        'Revenue': 'sum',
        'Profit': 'sum',
        'Actual_Sales': 'sum'
    }).round(2)
    print(promo_analysis)
    
    print("\n5. CATEGORY PERFORMANCE:")
    category_analysis = df.groupby('Category').agg({
        'Revenue': 'sum',
        'Profit': 'sum',
        'Lost_Sales': 'sum'
    }).round(2)
    print(category_analysis)
    
    print("\n6. STORE TYPE ANALYSIS:")
    store_analysis = df.groupby('Store_Type').agg({
        'Revenue': 'mean',
        'Profit': 'mean',
        'Forecast_Accuracy': 'mean'
    }).round(2)
    print(store_analysis)
    
    print("\n" + "=" * 60)
    print("\nColumn Names:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i}. {col}")
    
    print("\n" + "=" * 60)
    print("\nSample Data (first 3 rows):")
    print(df.head(3).to_string())
    
    print("\n" + "=" * 60)
    print("✓ Dataset generation complete!")
    print("✓ Ready for analysis and visualization")

if __name__ == '__main__':
    main()
