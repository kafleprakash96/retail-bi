# Power BI Import Package - Retail Analytics

## 📦 Package Contents

This package contains everything you need to recreate the Python visualizations in Power BI:

1. **comprehensive_retail_data.csv** - Your cleaned dataset (6000 rows, 40 columns)
2. **powerbi_dax_measures.txt** - 50+ pre-written DAX measures
3. **powerbi_visual_specifications.json** - Complete dashboard layout specifications
4. **POWER_BI_SETUP_GUIDE.md** - Step-by-step setup instructions

## 🚀 Quick Start (10 Minutes)

### Step 1: Import Data (2 min)
```
Power BI Desktop → Get Data → Text/CSV → comprehensive_retail_data.csv → Load
```

### Step 2: Add Key Measures (3 min)
Copy these essential measures from `powerbi_dax_measures.txt`:
- Total_Revenue
- Total_Profit
- Stockout_Rate
- Avg_Forecast_Accuracy
- Total_Lost_Sales
- Revenue_Growth_MoM

### Step 3: Create Dashboard Pages (5 min)
Follow the visual layouts in `powerbi_visual_specifications.json`:
- Page 1: Sales Decline Analysis (6 visuals)
- Page 2: Inventory Management (6 visuals)
- Page 3: Executive Summary (5 visuals)

## 📊 Dashboard Recreations

### Python → Power BI Mapping

| Python Visualization | Power BI Visual Type | Data Fields |
|---------------------|---------------------|-------------|
| Sales Trend Chart | Line Chart | Date, Revenue, Sales_MA7 |
| Store Performance | Bar Chart | Store_ID, Revenue, Profit |
| Holiday Impact | Column Chart | Holiday_Label, Revenue |
| External Factors | Scatter Chart | Fuel_Price, Revenue, CPI |
| Category Performance | Donut Chart | Category, Revenue |
| Stockout Analysis | Area Chart | Date, Stock_Status |
| Lost Sales | Bar Chart | Category, Lost_Sales |
| Forecast Accuracy | Histogram | Forecast_Accuracy bins |
| Inventory Costs | Stacked Column | Store_Type, Costs |
| Stock Distribution | Scatter Chart | Stock_Level, Optimal_Stock |

## 🎨 Visual Design Settings

### Color Scheme (Match Python Output)
- **Sales Decline:** #C73E1D (Red)
- **Growth/Positive:** #6A994E (Green)
- **Inventory Warning:** #F77F00 (Orange)
- **Primary:** #2E86AB (Blue)

### Chart Formatting
```
Font: Segoe UI
Title Size: 14pt Bold
Axis Labels: 10pt
Grid Lines: Light Gray (#E0E0E0)
Data Labels: Conditional (show for important values)
```

## 📁 File Locations

All files are in your project directory:
```
/Users/prakashkafle/Documents/cumberlands/assignments/analyzing_and-visualizing/retail-bi/

├── comprehensive_retail_data.csv          ← Import this
├── powerbi_dax_measures.txt               ← Copy measures
├── powerbi_visual_specifications.json     ← Layout guide
├── POWER_BI_SETUP_GUIDE.md                ← Detailed instructions
└── POWERBI_README.md                      ← This file
```

## 🔧 Advanced Features

### 1. Forecasting (Like Python's MA7)
- Select Revenue line chart
- Analytics pane → Add Forecast
- Set: 30 days, 95% confidence

### 2. Key Influencers (Machine Learning)
- Add "Key Influencers" visual
- Analyze: Revenue
- Explain by: Store_Type, Category, Holiday, etc.

### 3. Drill-Through
- Create page 4: "Store Detail"
- Enable drill-through on Store_ID
- Right-click any store → "Drill through"

### 4. Bookmarks
- Create bookmarks for:
  - Critical Stores View
  - Holiday Period Analysis
  - Inventory Crisis View

## 📊 Matching Python Outputs

### Sales Trend Visualization
**Python Code:**
```python
ax.plot(daily_sales['Date'], daily_sales['Revenue'])
ax.plot(daily_sales['Date'], daily_sales['MA7'], linestyle='--')
```

**Power BI:**
- Visual: Line Chart
- X-axis: Date (Day)
- Y-axis: Total_Revenue, Sales_MA7
- Line 2 style: Dashed

### Store Performance
**Python Code:**
```python
store_perf.sort_values('Revenue', ascending=True).plot(kind='barh')
```

**Power BI:**
- Visual: Bar Chart
- Y-axis: Store_ID
- X-axis: Total_Revenue
- Sort: Descending
- Top N: 15

### Stockout Analysis
**Python Code:**
```python
stockout_data = df.groupby(['Date', 'Stock_Status']).size()
ax.fill_between(dates, stockout_counts)
```

**Power BI:**
- Visual: Area Chart
- X-axis: Date (Week)
- Y-axis: Count
- Legend: Stock_Status
- Stacked: Yes

## 🎯 Key Metrics Dashboard

### KPI Cards Setup
1. **Total Revenue**
   - Measure: `Total_Revenue`
   - Format: `$#,##0`
   - Trend: `Revenue_Growth_MoM`

2. **Stockout Rate**
   - Measure: `Stockout_Rate`
   - Format: `0.0%`
   - Threshold: >5% = Red, >2% = Orange

3. **Forecast Accuracy**
   - Measure: `Avg_Forecast_Accuracy`
   - Format: `0.0%`
   - Target: >85% = Green

## 🔄 Data Refresh

### Manual Refresh
- Home → Refresh

### Scheduled Refresh (Power BI Service)
1. Publish to workspace
2. Dataset settings → Schedule refresh
3. Set frequency: Daily 6 AM

### Live Connection (Advanced)
Connect to Django API:
```python
# In Power BI Python script
import requests, pandas as pd
df = pd.read_csv('comprehensive_retail_data.csv')
```

## 📈 Performance Tips

✅ Use data types correctly (Date, Decimal, Integer)
✅ Limit visuals per page to 6-8
✅ Use slicers instead of multiple pages
✅ Enable query reduction for large datasets
✅ Use aggregations for 100k+ rows

## 🆘 Troubleshooting

**Problem:** Date not showing as timeline
**Solution:** Transform Data → Change type to Date

**Problem:** Measures returning blank
**Solution:** Check table relationships, verify field names

**Problem:** Slow performance
**Solution:** Use "Import" mode, not "DirectQuery"

**Problem:** Colors don't match Python
**Solution:** Format → Data colors → Use hex codes from this guide

## 📚 Resources

- **DAX Guide:** https://dax.guide/
- **Power BI Docs:** https://docs.microsoft.com/power-bi/
- **Community:** https://community.powerbi.com/

## ✅ Checklist

- [ ] Import comprehensive_retail_data.csv
- [ ] Add all DAX measures from powerbi_dax_measures.txt
- [ ] Create calculated columns (Sales_Performance_Category, Holiday_Label)
- [ ] Build Page 1: Sales Decline Analysis
- [ ] Build Page 2: Inventory Management
- [ ] Build Page 3: Executive Summary
- [ ] Add slicers (Date, Store_Type, Category)
- [ ] Configure colors to match Python output
- [ ] Add forecasting to Sales Trend
- [ ] Set up drill-through for Store Details
- [ ] Create bookmarks for key views
- [ ] Test all cross-filtering
- [ ] Publish to Power BI Service (optional)
- [ ] Export to PDF/PowerPoint

## 📧 Support

For questions about:
- **Data:** Check DATASET_DOCUMENTATION.md
- **Python Code:** See analytics/services/visualizer.py
- **Power BI:** Refer to POWER_BI_SETUP_GUIDE.md

---

**Last Updated:** November 15, 2025
**Version:** 1.0
**Dataset Version:** comprehensive_retail_data.csv (6000 rows, 40 columns, 2023-2024)
