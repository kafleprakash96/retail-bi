# Power BI Setup Guide - Retail Analytics Dashboard

## Quick Start (5 Minutes)

### Step 1: Import Data into Power BI

1. **Open Power BI Desktop**
   - Download from: https://powerbi.microsoft.com/desktop/ (if not installed)

2. **Import CSV File**
   - Click **Get Data** → **Text/CSV**
   - Navigate to: `comprehensive_retail_data.csv`
   - Click **Load** (or **Transform Data** if you want to review)

3. **Verify Data Types** (Optional - Transform Data)
   - Date → Date type
   - Revenue, Profit, Cost → Decimal Number
   - Store_ID, Product_ID → Whole Number
   - Stock_Status, Category → Text

### Step 2: Create DAX Measures (2 Minutes)

1. **In Power BI, click on "Data" view** (left sidebar)

2. **Right-click on the table** → **New Measure**

3. **Copy ALL measures from `powerbi_dax_measures.txt`**
   - Open the file `powerbi_dax_measures.txt`
   - For each measure, create a new measure and paste the DAX code
   - Or use the bulk import method below

4. **Bulk Import Measures** (Faster):
   - Open **External Tools** → **Tabular Editor** (if installed)
   - Or manually create 5-10 key measures first:
     - Total_Revenue
     - Total_Profit
     - Stockout_Rate
     - Avg_Forecast_Accuracy
     - Total_Lost_Sales

### Step 3: Create Calculated Columns (1 Minute)

1. **Right-click table** → **New Column**

2. **Add these columns:**

```dax
Sales_Performance_Category = 
SWITCH(
    TRUE(),
    'comprehensive_retail_data'[Sales_Variance_Pct] < -20, "Critical Decline",
    'comprehensive_retail_data'[Sales_Variance_Pct] < -10, "Moderate Decline",
    'comprehensive_retail_data'[Sales_Variance_Pct] < 0, "Slight Decline",
    "Growth"
)
```

```dax
Holiday_Label = 
IF('comprehensive_retail_data'[Is_Holiday_Season] = 1, "Holiday", "Regular")
```

```dax
Store_Size_Category = 
SWITCH(
    TRUE(),
    'comprehensive_retail_data'[Store_Size_SqFt] < 80000, "Small",
    'comprehensive_retail_data'[Store_Size_SqFt] < 120000, "Medium",
    "Large"
)
```

---

## Dashboard Pages Layout

### PAGE 1: Sales Decline Analysis

**Top KPI Cards:**
- Total_Revenue (with trend)
- Total_Profit
- Avg_Profit_Margin
- Revenue_Growth_MoM

**Visualizations:**

1. **Sales Trend Line Chart**
   - X-axis: Date (Day/Week)
   - Y-axis: Total_Revenue, Sales_MA7
   - Format: 2 lines with different colors

2. **Store Performance Bar Chart**
   - Y-axis: Store_ID (Top 15)
   - X-axis: Total_Revenue, Total_Profit
   - Sort: Descending by Revenue

3. **Holiday Impact Column Chart**
   - X-axis: Holiday_Label
   - Y-axis: Average Revenue
   - Colors: Green (Holiday), Red (Regular)

4. **External Factors Scatter Chart**
   - X-axis: Avg_Fuel_Price
   - Y-axis: Total_Revenue
   - Size: Avg_CPI
   - Legend: Avg_Unemployment

5. **Category Performance Donut Chart**
   - Legend: Category
   - Values: Total_Revenue
   - Show percentages

6. **Sales Variance Matrix**
   - Rows: Store_Type, Store_ID
   - Values: Avg_Sales_Variance
   - Conditional formatting: Red (-20) to Green (+10)

**Slicers:**
- Date (Timeline)
- Store_Type
- Category

---

### PAGE 2: Inventory Management

**Top KPI Cards:**
- Stockout_Rate
- Overstock_Rate
- Total_Lost_Sales
- Avg_Forecast_Accuracy

**Visualizations:**

1. **Stock Status Trend (Area Chart)**
   - X-axis: Date (Week)
   - Y-axis: Count of Stock_Status
   - Legend: Stock_Status (Stockout, Overstock, Optimal)

2. **Lost Sales by Category (Bar Chart)**
   - Y-axis: Category
   - X-axis: Total_Lost_Sales
   - Sort: Descending

3. **Forecast Accuracy Distribution (Column Chart)**
   - X-axis: Forecast_Accuracy (bins: 0-0.5, 0.5-0.7, 0.7-0.9, 0.9-1.0)
   - Y-axis: Count of rows
   - Colors: Red to Green gradient

4. **Inventory Costs Stacked Bar**
   - Y-axis: Store_Type
   - X-axis: Holding_Cost_Total, Stockout_Cost_Total
   - Legend: Cost type

5. **Stock Level vs Optimal Scatter**
   - X-axis: Stock_Level
   - Y-axis: Optimal_Stock
   - Size: Lost_Sales
   - Add reference line: y=x (diagonal)

6. **Inventory Turnover by Store (Gauge or Bar)**
   - Store_ID
   - Inventory_Turnover_Avg
   - Target line: 0.8

**Slicers:**
- Date (Timeline)
- Stock_Status
- Store_ID

---

### PAGE 3: Executive Summary

**Top Metrics Row:**
- Total_Revenue
- Total_Profit
- Total_Lost_Sales
- Stockout_Rate

**Visualizations:**

1. **Multi-Metric Trend (Line Chart)**
   - X-axis: Date (Month)
   - Y-axis: Total_Revenue, Total_Profit
   - Secondary axis: Total_Lost_Sales

2. **Problem Severity Matrix**
   - Rows: Store_ID
   - Columns: "Sales Decline", "Stockout", "Overstock"
   - Values: Count of issues
   - Heat map formatting

3. **External Factors Combo Chart**
   - X-axis: Date (Month)
   - Columns: Total_Revenue
   - Lines: Avg_Fuel_Price, Avg_Unemployment, Avg_CPI

4. **Top Issues Table**
   - Columns: Store_ID, Avg_Sales_Variance, Stockout_Rate, Total_Lost_Sales
   - Filter: Show stores with Sales_Variance < -10 OR Stockout_Rate > 5

5. **Key Influencers Visual**
   - Analyze: Total_Revenue
   - Explain by: Store_Type, Category, Holiday_Label, Fuel_Price, etc.

**Navigation Buttons:**
- "Sales Analysis" → Page 1
- "Inventory" → Page 2
- "Home" → Page 3

---

## Advanced Features

### 1. Add Forecasting
- Select Sales Trend chart
- Analytics pane → Add Forecast
- Set: 30 days forecast, 95% confidence

### 2. Set Up Drill-Through
- Create a 4th page: "Store Detail"
- Right-click Store_ID → Enable drill-through
- Add all store-specific visuals

### 3. Add Bookmarks
- Create bookmarks for:
  - "Critical Stores" (filtered view)
  - "Holiday Period"
  - "Inventory Crisis"

### 4. Custom Tooltips
- Create small tooltip pages
- Assign to main visuals for rich hover info

### 5. Conditional Formatting
- Use Sales_Variance_Color measure for backgrounds
- Set thresholds:
  - Red: < -20%
  - Orange: -20% to -10%
  - Yellow: -10% to 0%
  - Green: > 0%

---

## Publishing

### Option 1: Share PBIX File
1. Save as `Retail_Analytics_Dashboard.pbix`
2. Share file directly with stakeholders

### Option 2: Publish to Power BI Service
1. Click **Publish**
2. Sign in to Power BI Service
3. Choose workspace
4. Configure automatic refresh (if using live data)

### Option 3: Export to PDF/PowerPoint
1. File → Export to PDF (for reports)
2. File → Export to PowerPoint (for presentations)

---

## Tips for Best Results

✅ **Performance:**
- Keep dataset under 1GB for best performance
- Use summarized data for large datasets
- Disable auto-date hierarchy if not needed

✅ **Design:**
- Use consistent colors (Sales: Red, Inventory: Orange, Growth: Green)
- Limit visuals per page: 6-8 max
- Add white space between elements

✅ **Interactivity:**
- Use slicers for filtering
- Enable cross-filtering between visuals
- Add clear visual titles

✅ **Accessibility:**
- Use high contrast colors
- Add alt text to visuals
- Test with screen readers

---

## Troubleshooting

**Issue: Date not recognized**
- Solution: Transform Data → Change type to Date

**Issue: Measures showing wrong values**
- Solution: Check data types (Revenue should be Decimal)

**Issue: Slow performance**
- Solution: Reduce data size, use aggregations

**Issue: Visuals not cross-filtering**
- Solution: Check Edit Interactions (Format → Edit Interactions)

---

## Next Steps

1. ✅ Import data from CSV
2. ✅ Add DAX measures
3. ✅ Create 3 dashboard pages
4. ✅ Add slicers and filters
5. ✅ Set up bookmarks
6. ✅ Publish to Power BI Service
7. ✅ Share with stakeholders

---

## Resources

- Power BI Documentation: https://docs.microsoft.com/power-bi/
- DAX Reference: https://dax.guide/
- Community Forums: https://community.powerbi.com/

---

**Created:** November 15, 2025
**Version:** 1.0
**Dataset:** comprehensive_retail_data.csv (6000 rows, 40 columns)
