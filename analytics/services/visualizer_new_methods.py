"""
New visualization methods for Sales Decline and Inventory Problems
Add these methods to the ChartGenerator class in visualizer.py
"""

def generate_sales_trend_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    SALES VIZ 1: Sales Trend with Moving Average
    Detects declining sales patterns over time
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    # Try to find sales and date columns
    sales_col = None
    date_col = None
    
    for col in ['Weekly_Sales', 'Revenue', 'Sales', 'Total_Sales']:
        if col in df.columns:
            sales_col = col
            break
    
    for col in ['Date', 'Week_Date', 'Transaction_Date', 'Timestamp']:
        if col in df.columns:
            date_col = col
            break
    
    if not sales_col or not date_col:
        logger.warning(f"[SALES_TREND] Missing required columns. Sales: {sales_col}, Date: {date_col}")
        return None
    
    try:
        df_temp = df.copy()
        df_temp[date_col] = pd.to_datetime(df_temp[date_col])
        daily_sales = df_temp.groupby(date_col)[sales_col].sum().reset_index()
        
        fig, ax = plt.subplots(figsize=(16, 7))
        ax.plot(daily_sales[date_col], daily_sales[sales_col], linewidth=2.5, 
               color='#2E86AB', marker='o', markersize=3, label=f'{sales_col}', alpha=0.7)
        
        # Add 7-day moving average
        daily_sales['MA7'] = daily_sales[sales_col].rolling(window=7, min_periods=1).mean()
        ax.plot(daily_sales[date_col], daily_sales['MA7'], linewidth=3.5, 
               color='#C73E1D', linestyle='--', label='7-Day Moving Average')
        
        ax.set_title(title, fontsize=20, fontweight='bold', pad=20)
        ax.set_xlabel('Date', fontsize=14, fontweight='bold')
        ax.set_ylabel(f'{sales_col} ($)', fontsize=14, fontweight='bold')
        ax.legend(fontsize=13, loc='best')
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        filepath = self.static_dir / f'sales_trend_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        # Calculate trend
        if len(daily_sales) >= 30:
            revenue_change = ((daily_sales[sales_col].tail(30).mean() - daily_sales[sales_col].head(30).mean()) / 
                            daily_sales[sales_col].head(30).mean() * 100)
        else:
            revenue_change = 0
        
        interpretation = (
            f"**📉 Sales Decline Detection:**\n\n"
            f"• Average Daily {sales_col}: ${daily_sales[sales_col].mean():,.2f}\n"
            f"• Trend: **{'📉 DECLINING' if revenue_change < 0 else '📈 GROWING'}** by {abs(revenue_change):.1f}%\n"
            f"• Peak Day: ${daily_sales[sales_col].max():,.2f}\n"
            f"• Lowest Day: ${daily_sales[sales_col].min():,.2f}\n\n"
            f"**Action:** {'⚠️ URGENT - Revenue declining! Review pricing, promotions, and competition.' if revenue_change < -5 else '✓ Sales trend is healthy.'}"
        )
        
        return {
            'path': f'analytics/charts/sales_trend_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[SALES_TREND] Error: {str(e)}", exc_info=True)
        return None


def generate_store_performance_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    SALES VIZ 2: Store Performance - Identify underperformers
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    store_col = None
    sales_col = None
    profit_col = None
    
    for col in ['Store', 'Store_ID', 'Store_Type', 'Region', 'Location']:
        if col in df.columns:
            store_col = col
            break
    
    for col in ['Weekly_Sales', 'Revenue', 'Sales']:
        if col in df.columns:
            sales_col = col
            break
    
    for col in ['Profit', 'Net_Profit', 'Profit_Amount']:
        if col in df.columns:
            profit_col = col
            break
    
    if not store_col or not sales_col:
        logger.warning(f"[STORE_PERF] Missing columns. Store: {store_col}, Sales: {sales_col}")
        return None
    
    try:
        store_perf = df.groupby(store_col).agg({
            sales_col: 'sum',
            profit_col: 'sum' if profit_col else sales_col: 'mean'
        }).sort_values(sales_col, ascending=True).head(15)  # Top 15 for readability
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        avg_metric = store_perf[profit_col if profit_col else sales_col].mean()
        colors = ['#C73E1D' if val < avg_metric else '#6A994E' 
                 for val in store_perf[profit_col if profit_col else sales_col]]
        
        bars = ax.barh(store_perf.index.astype(str), store_perf[sales_col]/1000, 
                      color=colors, edgecolor='black', linewidth=2)
        
        ax.axvline(store_perf[sales_col].mean()/1000, color='blue', 
                  linestyle='--', linewidth=2.5, label=f'Average: ${store_perf[sales_col].mean()/1000:,.1f}K')
        
        ax.set_title(title, fontsize=20, fontweight='bold', pad=20)
        ax.set_xlabel(f'Total {sales_col} (Thousands $)', fontsize=14, fontweight='bold')
        ax.set_ylabel(store_col, fontsize=14, fontweight='bold')
        ax.legend(fontsize=12)
        ax.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        filepath = self.static_dir / f'store_performance_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        worst_store = store_perf.index[0]
        best_store = store_perf.index[-1]
        
        interpretation = (
            f"**🏪 Underperforming Stores Analysis:**\n\n"
            f"• Worst Performer: **{worst_store}** (${store_perf[sales_col].iloc[0]:,.0f})\n"
            f"• Best Performer: **{best_store}** (${store_perf[sales_col].iloc[-1]:,.0f})\n"
            f"• Performance Gap: ${store_perf[sales_col].iloc[-1] - store_perf[sales_col].iloc[0]:,.0f}\n\n"
            f"**Action:** Red bars = underperformers needing immediate attention (promotions, staffing, inventory review)."
        )
        
        return {
            'path': f'analytics/charts/store_performance_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[STORE_PERF] Error: {str(e)}", exc_info=True)
        return None


def generate_holiday_impact_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    SALES VIZ 3: Holiday Impact on Sales
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    holiday_col = None
    sales_col = None
    
    for col in ['Holiday_Flag', 'Is_Holiday', 'Is_Holiday_Season', 'Holiday']:
        if col in df.columns:
            holiday_col = col
            break
    
    for col in ['Weekly_Sales', 'Revenue', 'Sales']:
        if col in df.columns:
            sales_col = col
            break
    
    if not holiday_col or not sales_col:
        logger.warning(f"[HOLIDAY] Missing columns. Holiday: {holiday_col}, Sales: {sales_col}")
        return None
    
    try:
        holiday_impact = df.groupby(holiday_col)[sales_col].mean()
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        labels = ['Regular Days', 'Holiday Period'] if len(holiday_impact) == 2 else holiday_impact.index.astype(str)
        bars = ax.bar(labels, holiday_impact.values,
                     color=['#2E86AB', '#6A994E'][:len(holiday_impact)], 
                     edgecolor='black', linewidth=2.5, width=0.5)
        
        ax.set_title(title, fontsize=20, fontweight='bold', pad=20)
        ax.set_ylabel(f'Average {sales_col} ($)', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:,.0f}', ha='center', va='bottom', 
                   fontweight='bold', fontsize=13)
        
        plt.tight_layout()
        filepath = self.static_dir / f'holiday_impact_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        if len(holiday_impact) >= 2:
            holiday_boost = ((holiday_impact.iloc[-1] - holiday_impact.iloc[0]) / 
                           holiday_impact.iloc[0] * 100)
        else:
            holiday_boost = 0
        
        interpretation = (
            f"**🎄 Holiday Season Impact:**\n\n"
            f"• Holiday Sales Boost: **{holiday_boost:.1f}%** increase\n"
            f"• Regular Period: ${holiday_impact.iloc[0]:,.2f} avg\n"
            f"• Holiday Period: ${holiday_impact.iloc[-1]:,.2f} avg\n\n"
            f"**Action:** Prepare extra inventory for holidays. Schedule promotions during peak seasons."
        )
        
        return {
            'path': f'analytics/charts/holiday_impact_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[HOLIDAY] Error: {str(e)}", exc_info=True)
        return None


def generate_external_factors_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    SALES VIZ 4: External Factors (Fuel Price, CPI, Unemployment)
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    sales_col = None
    for col in ['Weekly_Sales', 'Revenue', 'Sales']:
        if col in df.columns:
            sales_col = col
            break
    
    if not sales_col:
        return None
    
    try:
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        factors = [
            ('Fuel_Price', 'Fuel Price', axes[0]),
            ('CPI', 'Consumer Price Index', axes[1]),
            ('Unemployment', 'Unemployment Rate', axes[2])
        ]
        
        plotted = 0
        for col_name, label, ax in factors:
            if col_name in df.columns:
                bins = pd.cut(df[col_name], bins=5)
                impact = df.groupby(bins)[sales_col].mean()
                
                ax.plot(range(len(impact)), impact.values, 
                       marker='o', markersize=10, linewidth=3, color='#C73E1D')
                ax.set_title(f'{label} Impact', fontsize=14, fontweight='bold')
                ax.set_xlabel(f'{label} Level', fontsize=11)
                ax.set_ylabel(f'Avg {sales_col} ($)', fontsize=11)
                ax.set_xticks(range(len(impact)))
                ax.set_xticklabels(['Low', 'Med-Low', 'Medium', 'Med-High', 'High'], rotation=45)
                ax.grid(True, alpha=0.3)
                plotted += 1
            else:
                ax.text(0.5, 0.5, f'{label}\nData Not Available', 
                       ha='center', va='center', fontsize=12, color='gray')
                ax.axis('off')
        
        if plotted == 0:
            return None
        
        plt.suptitle(title, fontsize=18, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        filepath = self.static_dir / f'external_factors_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        interpretation = (
            f"**⛽ External Economic Factors:**\n\n"
            f"External factors like fuel prices, inflation (CPI), and unemployment significantly impact consumer spending.\n\n"
            f"**Action:** Monitor these indicators to adjust pricing and promotions proactively."
        )
        
        return {
            'path': f'analytics/charts/external_factors_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[EXTERNAL] Error: {str(e)}", exc_info=True)
        return None


def generate_category_performance_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    SALES VIZ 5: Category Performance
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    category_col = None
    sales_col = None
    
    for col in ['Category', 'Product_Category', 'Dept', 'Department']:
        if col in df.columns:
            category_col = col
            break
    
    for col in ['Weekly_Sales', 'Revenue', 'Sales']:
        if col in df.columns:
            sales_col = col
            break
    
    if not category_col or not sales_col:
        return None
    
    try:
        category_perf = df.groupby(category_col)[sales_col].sum().sort_values(ascending=True).head(12)
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        colors = plt.cm.RdYlGn(range(len(category_perf)))
        bars = ax.barh(category_perf.index.astype(str), category_perf.values/1000, 
                      color=colors, edgecolor='black', linewidth=2)
        
        ax.set_title(title, fontsize=20, fontweight='bold', pad=20)
        ax.set_xlabel(f'Total {sales_col} (Thousands $)', fontsize=14, fontweight='bold')
        ax.set_ylabel('Category', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        filepath = self.static_dir / f'category_performance_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        interpretation = (
            f"**📦 Category Performance:**\n\n"
            f"• Worst: **{category_perf.index[0]}** (${category_perf.iloc[0]:,.0f})\n"
            f"• Best: **{category_perf.index[-1]}** (${category_perf.iloc[-1]:,.0f})\n\n"
            f"**Action:** Focus marketing on underperforming categories. Consider discontinuing worst performers."
        )
        
        return {
            'path': f'analytics/charts/category_performance_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[CATEGORY] Error: {str(e)}", exc_info=True)
        return None


# ============================================================================
# INVENTORY MANAGEMENT VISUALIZATIONS (5 charts)
# ============================================================================

def generate_stockout_overstock_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    INVENTORY VIZ 1: Stockout vs Overstock by Category
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    if 'Stock_Status' not in df.columns:
        return None
    
    category_col = None
    for col in ['Category', 'Product_Category', 'Store', 'Store_Type']:
        if col in df.columns:
            category_col = col
            break
    
    if not category_col:
        return None
    
    try:
        inventory_issues = df[df['Stock_Status'].isin(['Stockout', 'Overstock'])]
        issue_by_category = inventory_issues.groupby([category_col, 'Stock_Status']).size().unstack(fill_value=0)
        
        # Limit to top 12 categories for readability
        issue_by_category['total'] = issue_by_category.sum(axis=1)
        issue_by_category = issue_by_category.nlargest(12, 'total').drop('total', axis=1)
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        issue_by_category.plot(kind='bar', ax=ax, color=['#F18F01', '#C73E1D'], 
                              edgecolor='black', linewidth=1.5, width=0.7)
        
        ax.set_title(title, fontsize=20, fontweight='bold', pad=20)
        ax.set_xlabel(category_col, fontsize=14, fontweight='bold')
        ax.set_ylabel('Number of Incidents', fontsize=14, fontweight='bold')
        ax.legend(['Overstock (Capital Tied)', 'Stockout (Lost Sales)'], 
                 fontsize=12, loc='upper right')
        ax.grid(True, alpha=0.3, axis='y')
        plt.xticks(rotation=45, ha='right')
        
        plt.tight_layout()
        filepath = self.static_dir / f'stockout_overstock_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        total_stockouts = (df['Stock_Status'] == 'Stockout').sum()
        total_overstock = (df['Stock_Status'] == 'Overstock').sum()
        
        interpretation = (
            f"**📊 Inventory Mismanagement:**\n\n"
            f"• Total Stockouts: **{total_stockouts}** (lost sales!)\n"
            f"• Total Overstock: **{total_overstock}** (capital tied up)\n\n"
            f"**Action:** Categories with high bars need better demand forecasting and inventory optimization."
        )
        
        return {
            'path': f'analytics/charts/stockout_overstock_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[STOCKOUT] Error: {str(e)}", exc_info=True)
        return None


def generate_lost_sales_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    INVENTORY VIZ 2: Lost Sales Due to Stockouts
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    if 'Lost_Sales' not in df.columns:
        return None
    
    group_col = None
    for col in ['Store', 'Store_Type', 'Category', 'Region']:
        if col in df.columns:
            group_col = col
            break
    
    if not group_col:
        return None
    
    try:
        lost_sales = df.groupby(group_col)['Lost_Sales'].sum().sort_values(ascending=False).head(12)
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        bars = ax.bar(range(len(lost_sales)), lost_sales.values,
                     color='#C73E1D', edgecolor='black', linewidth=2)
        
        ax.set_title(title, fontsize=20, fontweight='bold', pad=20)
        ax.set_ylabel('Lost Sales (Units)', fontsize=14, fontweight='bold')
        ax.set_xlabel(group_col, fontsize=14, fontweight='bold')
        ax.set_xticks(range(len(lost_sales)))
        ax.set_xticklabels(lost_sales.index.astype(str), rotation=45, ha='right')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for i, bar in enumerate(bars):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height):,}', ha='center', va='bottom', 
                   fontweight='bold', fontsize=10)
        
        plt.tight_layout()
        filepath = self.static_dir / f'lost_sales_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        total_lost = df['Lost_Sales'].sum()
        
        interpretation = (
            f"**💸 Revenue Loss from Stockouts:**\n\n"
            f"• Total Lost Sales: **{total_lost:,.0f} units**\n"
            f"• Worst Offender: **{lost_sales.index[0]}** ({lost_sales.iloc[0]:,.0f} units)\n\n"
            f"**Action:** Urgent inventory replenishment needed for high-loss categories."
        )
        
        return {
            'path': f'analytics/charts/lost_sales_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[LOST_SALES] Error: {str(e)}", exc_info=True)
        return None


def generate_forecast_accuracy_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    INVENTORY VIZ 3: Forecast Accuracy by Category
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    if 'Forecast_Accuracy' not in df.columns:
        return None
    
    category_col = None
    for col in ['Category', 'Product_Category', 'Store_Type']:
        if col in df.columns:
            category_col = col
            break
    
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
        
        # Left: Distribution
        forecast_bins = pd.cut(df['Forecast_Accuracy'], 
                              bins=[0, 0.6, 0.7, 0.8, 0.9, 1.0],
                              labels=['Poor\n<60%', 'Fair\n60-70%', 'Good\n70-80%', 
                                     'V.Good\n80-90%', 'Excellent\n90%+'])
        accuracy_dist = forecast_bins.value_counts().sort_index()
        
        colors_accuracy = ['#C73E1D', '#F18F01', '#FFD60A', '#A7C957', '#6A994E']
        bars1 = ax1.bar(range(len(accuracy_dist)), accuracy_dist.values, 
                       color=colors_accuracy[:len(accuracy_dist)], 
                       edgecolor='black', linewidth=2, width=0.6)
        
        ax1.set_title('Forecast Accuracy Distribution', fontsize=16, fontweight='bold')
        ax1.set_ylabel('Count', fontsize=12, fontweight='bold')
        ax1.set_xticks(range(len(accuracy_dist)))
        ax1.set_xticklabels(accuracy_dist.index, fontsize=11, fontweight='bold')
        ax1.grid(True, alpha=0.3, axis='y')
        
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        # Right: By Category (if available)
        if category_col:
            cat_accuracy = df.groupby(category_col)['Forecast_Accuracy'].mean().sort_values().head(10)
            colors_cat = ['#C73E1D' if x < 0.7 else '#6A994E' for x in cat_accuracy.values]
            
            ax2.barh(cat_accuracy.index.astype(str), cat_accuracy.values * 100,
                    color=colors_cat, edgecolor='black', linewidth=1.5)
            ax2.axvline(70, color='blue', linestyle='--', linewidth=2, label='70% Threshold')
            ax2.set_title('Forecast Accuracy by Category', fontsize=16, fontweight='bold')
            ax2.set_xlabel('Accuracy (%)', fontsize=12, fontweight='bold')
            ax2.legend()
            ax2.grid(True, alpha=0.3, axis='x')
        
        plt.suptitle(title, fontsize=18, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        filepath = self.static_dir / f'forecast_accuracy_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        poor_forecasts = (df['Forecast_Accuracy'] < 0.7).sum()
        poor_pct = poor_forecasts / len(df) * 100
        
        interpretation = (
            f"**🎯 Demand Forecasting Quality:**\n\n"
            f"• Poor Forecasts (<70%): **{poor_forecasts}** ({poor_pct:.1f}%)\n"
            f"• Average Accuracy: **{df['Forecast_Accuracy'].mean()*100:.1f}%**\n\n"
            f"**Action:** Improve forecasting models for red categories to reduce inventory issues."
        )
        
        return {
            'path': f'analytics/charts/forecast_accuracy_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[FORECAST] Error: {str(e)}", exc_info=True)
        return None


def generate_inventory_cost_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    INVENTORY VIZ 4: Inventory Costs (Holding vs Stockout)
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    has_holding = 'Holding_Cost' in df.columns
    has_stockout = 'Stockout_Cost' in df.columns
    
    if not has_holding and not has_stockout:
        return None
    
    group_col = None
    for col in ['Category', 'Store_Type', 'Store', 'Region']:
        if col in df.columns:
            group_col = col
            break
    
    if not group_col:
        return None
    
    try:
        cost_data = df.groupby(group_col).agg({
            'Holding_Cost': 'sum' if has_holding else lambda x: 0,
            'Stockout_Cost': 'sum' if has_stockout else lambda x: 0
        }).head(12)
        
        cost_data['Total_Cost'] = cost_data['Holding_Cost'] + cost_data['Stockout_Cost']
        cost_data = cost_data.sort_values('Total_Cost', ascending=False)
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        x = range(len(cost_data))
        width = 0.35
        
        bars1 = ax.bar([i - width/2 for i in x], cost_data['Holding_Cost'], width,
                      label='Holding Cost (Overstock)', color='#F18F01', edgecolor='black', linewidth=1.5)
        bars2 = ax.bar([i + width/2 for i in x], cost_data['Stockout_Cost'], width,
                      label='Stockout Cost (Lost Revenue)', color='#C73E1D', edgecolor='black', linewidth=1.5)
        
        ax.set_title(title, fontsize=20, fontweight='bold', pad=20)
        ax.set_ylabel('Cost ($)', fontsize=14, fontweight='bold')
        ax.set_xlabel(group_col, fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(cost_data.index.astype(str), rotation=45, ha='right')
        ax.legend(fontsize=12, loc='upper right')
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        filepath = self.static_dir / f'inventory_cost_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        total_holding = df['Holding_Cost'].sum() if has_holding else 0
        total_stockout = df['Stockout_Cost'].sum() if has_stockout else 0
        
        interpretation = (
            f"**💰 Inventory Cost Analysis:**\n\n"
            f"• Total Holding Costs: **${total_holding:,.2f}** (tied capital)\n"
            f"• Total Stockout Costs: **${total_stockout:,.2f}** (lost revenue)\n"
            f"• Combined Cost: **${total_holding + total_stockout:,.2f}**\n\n"
            f"**Action:** Balance inventory levels to minimize both costs."
        )
        
        return {
            'path': f'analytics/charts/inventory_cost_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[INV_COST] Error: {str(e)}", exc_info=True)
        return None


def generate_inventory_distribution_chart(self, df: pd.DataFrame, csv_id: int, title: str) -> Dict[str, Any]:
    """
    INVENTORY VIZ 5: Inventory Health Distribution
    """
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import pandas as pd
    import logging
    
    logger = logging.getLogger(__name__)
    
    if 'Stock_Status' not in df.columns:
        return None
    
    try:
        stock_counts = df['Stock_Status'].value_counts()
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
        
        # Left: Pie chart
        colors_status = {'Optimal': '#6A994E', 'Normal': '#A7C957', 
                       'Overstock': '#F18F01', 'Stockout': '#C73E1D'}
        pie_colors = [colors_status.get(x, '#999999') for x in stock_counts.index]
        
        wedges, texts, autotexts = ax1.pie(stock_counts.values, labels=stock_counts.index, 
                                            autopct='%1.1f%%', colors=pie_colors,
                                            startangle=90, textprops={'fontweight': 'bold', 'fontsize': 12})
        ax1.set_title('Inventory Status Distribution', fontsize=16, fontweight='bold')
        
        # Right: Bar chart
        bars = ax2.bar(range(len(stock_counts)), stock_counts.values,
                      color=[colors_status.get(x, '#999999') for x in stock_counts.index],
                      edgecolor='black', linewidth=2)
        
        ax2.set_title('Inventory Status Frequency', fontsize=16, fontweight='bold')
        ax2.set_ylabel('Count', fontsize=12, fontweight='bold')
        ax2.set_xticks(range(len(stock_counts)))
        ax2.set_xticklabels(stock_counts.index, rotation=45, ha='right', fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')
        
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        plt.suptitle(title, fontsize=18, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        filepath = self.static_dir / f'inventory_distribution_{csv_id}.png'
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        total = len(df)
        optimal_rate = stock_counts.get('Optimal', 0) / total * 100
        stockout_rate = stock_counts.get('Stockout', 0) / total * 100
        overstock_rate = stock_counts.get('Overstock', 0) / total * 100
        
        interpretation = (
            f"**📊 Inventory Health Overview:**\n\n"
            f"• Optimal Stock: **{optimal_rate:.1f}%**\n"
            f"• Stockout Issues: **{stockout_rate:.1f}%** ❌\n"
            f"• Overstock Issues: **{overstock_rate:.1f}%** ⚠️\n\n"
            f"**Action:** Target 80%+ optimal stock through better forecasting and replenishment."
        )
        
        return {
            'path': f'analytics/charts/inventory_distribution_{csv_id}.png',
            'interpretation': interpretation,
            'title': title
        }
    except Exception as e:
        logger.error(f"[INV_DIST] Error: {str(e)}", exc_info=True)
        return None
