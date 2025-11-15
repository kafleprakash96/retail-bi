"""
Visualization Service
Generates charts using matplotlib and saves them as PNG files
"""
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import io
import base64
import logging

# Configure logger
logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['figure.dpi'] = 100


class ChartGenerator:
    """
    Generates various types of charts for retail analytics
    """
    
    def __init__(self, static_dir: str):
        """
        Initialize chart generator
        
        Args:
            static_dir: Directory to save chart images
        """
        self.static_dir = Path(static_dir)
        self.static_dir.mkdir(parents=True, exist_ok=True)
    
    def _save_figure(self, fig, filename: str) -> str:
        """
        Save matplotlib figure to file
        
        Args:
            fig: matplotlib figure
            filename: Name of the file
            
        Returns:
            str: Relative path to saved file
        """
        filepath = self.static_dir / filename
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        return f'analytics/charts/{filename}'
    
    def generate_line_chart(self, df: pd.DataFrame, x_col: str, y_col: str, 
                           title: str, filename: str) -> Dict[str, Any]:
        """
        Generate line chart for time-series data
        
        Args:
            df: DataFrame containing the data
            x_col: Column name for x-axis
            y_col: Column name for y-axis
            title: Chart title
            filename: Output filename
            
        Returns:
            dict: Chart info including path and interpretation
        """
        logger.info(f"[VIZ_LINE] Generating line chart: '{title}'")
        logger.info(f"[VIZ_LINE] X-axis: {x_col}, Y-axis: {y_col}, Data points: {len(df)}")
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        # Sort by x column if it's datetime
        plot_df = df.copy()
        if pd.api.types.is_datetime64_any_dtype(plot_df[x_col]):
            plot_df = plot_df.sort_values(x_col)
            logger.info(f"[VIZ_LINE] Date range: {plot_df[x_col].min()} to {plot_df[x_col].max()}")
        
        ax.plot(plot_df[x_col], plot_df[y_col], linewidth=2, color='#2E86AB', marker='o', markersize=4)
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(y_col, fontsize=12)
        ax.grid(True, alpha=0.3)
        
        # Rotate x-axis labels if they're dates
        if pd.api.types.is_datetime64_any_dtype(plot_df[x_col]):
            plt.xticks(rotation=45, ha='right')
        
        plt.tight_layout()
        
        chart_path = self._save_figure(fig, filename)
        
        # Calculate trend
        if len(plot_df) > 1:
            trend = "increasing" if plot_df[y_col].iloc[-1] > plot_df[y_col].iloc[0] else "decreasing"
            pct_change = ((plot_df[y_col].iloc[-1] - plot_df[y_col].iloc[0]) / plot_df[y_col].iloc[0]) * 100
            logger.info(f"[VIZ_LINE] Trend: {trend.upper()} by {abs(pct_change):.2f}%")
        else:
            trend = "stable"
        
        mean_val = plot_df[y_col].mean()
        min_val = plot_df[y_col].min()
        max_val = plot_df[y_col].max()
        logger.info(f"[VIZ_LINE] {y_col} - Mean: {mean_val:.2f}, Min: {min_val:.2f}, Max: {max_val:.2f}, Range: {max_val - min_val:.2f}")
        logger.info(f"[VIZ_LINE] Chart saved: {filename}")
        
        interpretation = (
            f"This line chart shows the trend of {y_col} over {x_col}. "
            f"The overall trend appears to be {trend}. "
            f"Average {y_col}: {plot_df[y_col].mean():.2f}, "
            f"Range: {plot_df[y_col].min():.2f} to {plot_df[y_col].max():.2f}. "
            f"Look for patterns such as seasonality, spikes, or dips that may indicate important events or trends."
        )
        
        return {
            'path': chart_path,
            'interpretation': interpretation,
            'title': title
        }
    
    def generate_bar_chart(self, df: pd.DataFrame, x_col: str, y_col: str,
                          title: str, filename: str, agg_func: str = 'sum') -> Dict[str, Any]:
        """
        Generate bar chart for categorical comparisons
        
        Args:
            df: DataFrame containing the data
            x_col: Column name for x-axis (categories)
            y_col: Column name for y-axis (values)
            title: Chart title
            filename: Output filename
            agg_func: Aggregation function ('sum', 'mean', 'count')
            
        Returns:
            dict: Chart info including path and interpretation
        """
        logger.info(f"[VIZ_BAR] Generating bar chart: '{title}'")
        logger.info(f"[VIZ_BAR] X-axis: {x_col}, Y-axis: {y_col}, Aggregation: {agg_func}")
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Aggregate data
        if agg_func == 'sum':
            plot_data = df.groupby(x_col)[y_col].sum().sort_values(ascending=False)
        elif agg_func == 'mean':
            plot_data = df.groupby(x_col)[y_col].mean().sort_values(ascending=False)
        else:
            plot_data = df.groupby(x_col)[y_col].count().sort_values(ascending=False)
        
        logger.info(f"[VIZ_BAR] Categories: {len(plot_data)}, Showing: {min(len(plot_data), 20)}")
        logger.info(f"[VIZ_BAR] Top 3 categories: {plot_data.head(3).to_dict()}")
        
        # Limit to top 20 categories if too many
        if len(plot_data) > 20:
            plot_data = plot_data.head(20)
            logger.warning(f"[VIZ_BAR] Limited to top 20 categories out of {len(plot_data)}")
        
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(plot_data)))
        plot_data.plot(kind='bar', ax=ax, color=colors, edgecolor='black', linewidth=0.5)
        
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(f'{agg_func.capitalize()} of {y_col}', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        plt.xticks(rotation=45, ha='right')
        
        plt.tight_layout()
        
        chart_path = self._save_figure(fig, filename)
        
        top_category = plot_data.index[0]
        top_value = plot_data.iloc[0]
        bottom_category = plot_data.index[-1]
        bottom_value = plot_data.iloc[-1]
        
        logger.info(f"[VIZ_BAR] Highest: {top_category} = {top_value:.2f}, Lowest: {bottom_category} = {bottom_value:.2f}")
        logger.info(f"[VIZ_BAR] Total {agg_func}: {plot_data.sum():.2f}, Average: {plot_data.mean():.2f}")
        logger.info(f"[VIZ_BAR] Chart saved: {filename}")
        
        interpretation = (
            f"This bar chart compares {y_col} across different {x_col}. "
            f"The highest value is '{top_category}' with {agg_func} of {top_value:.2f}. "
            f"This visualization helps identify which categories contribute most to {y_col}. "
            f"Use this to prioritize focus areas or identify outliers in your retail data."
        )
        
        return {
            'path': chart_path,
            'interpretation': interpretation,
            'title': title
        }
    
    def generate_scatter_plot(self, df: pd.DataFrame, x_col: str, y_col: str,
                             title: str, filename: str, add_trendline: bool = True) -> Dict[str, Any]:
        """
        Generate scatter plot to show relationship between two variables
        
        Args:
            df: DataFrame containing the data
            x_col: Column name for x-axis
            y_col: Column name for y-axis
            title: Chart title
            filename: Output filename
            add_trendline: Whether to add regression line
            
        Returns:
            dict: Chart info including path and interpretation
        """
        logger.info(f"[VIZ_SCATTER] Generating scatter plot: '{title}'")
        logger.info(f"[VIZ_SCATTER] X-axis: {x_col}, Y-axis: {y_col}, Trendline: {add_trendline}")
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Remove NaN values
        plot_df = df[[x_col, y_col]].dropna()
        original_count = len(df)
        logger.info(f"[VIZ_SCATTER] Data points: {len(plot_df)} (removed {original_count - len(plot_df)} NaN values)")
        
        ax.scatter(plot_df[x_col], plot_df[y_col], alpha=0.6, s=50, 
                  color='#A23B72', edgecolors='black', linewidth=0.5)
        
        # Add trendline
        if add_trendline and len(plot_df) > 1:
            z = np.polyfit(plot_df[x_col], plot_df[y_col], 1)
            p = np.poly1d(z)
            ax.plot(plot_df[x_col], p(plot_df[x_col]), "r--", alpha=0.8, linewidth=2, label='Trend line')
            ax.legend()
            logger.info(f"[VIZ_SCATTER] Trendline equation: y = {z[0]:.2f}x + {z[1]:.2f}")
        
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(y_col, fontsize=12)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        chart_path = self._save_figure(fig, filename)
        
        # Calculate correlation
        correlation = plot_df[x_col].corr(plot_df[y_col])
        
        if abs(correlation) > 0.7:
            strength = "strong"
        elif abs(correlation) > 0.4:
            strength = "moderate"
        else:
            strength = "weak"
        
        direction = "positive" if correlation > 0 else "negative"
        
        logger.info(f"[VIZ_SCATTER] Correlation: {correlation:.4f} ({strength} {direction})")
        logger.info(f"[VIZ_SCATTER] Chart saved: {filename}")
        
        interpretation = (
            f"This scatter plot reveals the relationship between {x_col} and {y_col}. "
            f"The correlation coefficient is {correlation:.3f}, indicating a {strength} {direction} relationship. "
            f"{'As ' + x_col + ' increases, ' + y_col + ' tends to ' + ('increase' if correlation > 0 else 'decrease') + '. ' if abs(correlation) > 0.3 else 'There appears to be little linear relationship between these variables. '}"
            f"This can help identify factors that influence {y_col}."
        )
        
        return {
            'path': chart_path,
            'interpretation': interpretation,
            'title': title,
            'correlation': correlation
        }
    
    def generate_heatmap(self, df: pd.DataFrame, title: str, filename: str) -> Dict[str, Any]:
        """
        Generate correlation heatmap for numeric columns
        
        Args:
            df: DataFrame containing the data
            title: Chart title
            filename: Output filename
            
        Returns:
            dict: Chart info including path and interpretation
        """
        logger.info(f"[VIZ_HEATMAP] Generating correlation heatmap: '{title}'")
        
        # Get only numeric columns
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.empty or len(numeric_df.columns) < 2:
            logger.warning("[VIZ_HEATMAP] Insufficient numeric columns for heatmap")
            return {
                'path': None,
                'interpretation': 'Not enough numeric columns to generate correlation heatmap.',
                'title': title
            }
        
        logger.info(f"[VIZ_HEATMAP] Analyzing {len(numeric_df.columns)} numeric columns: {numeric_df.columns.tolist()}")
        
        # Calculate correlation matrix
        corr_matrix = numeric_df.corr()
        
        fig, ax = plt.subplots(figsize=(14, 10))
        
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8},
                   ax=ax, vmin=-1, vmax=1)
        
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        
        plt.tight_layout()
        
        chart_path = self._save_figure(fig, filename)
        
        # Find strongest correlations (excluding diagonal)
        corr_pairs = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_pairs.append({
                    'var1': corr_matrix.columns[i],
                    'var2': corr_matrix.columns[j],
                    'corr': corr_matrix.iloc[i, j]
                })
        
        corr_pairs = sorted(corr_pairs, key=lambda x: abs(x['corr']), reverse=True)
        
        top_corr = corr_pairs[0] if corr_pairs else None
        
        logger.info(f"[VIZ_HEATMAP] Total correlation pairs: {len(corr_pairs)}")
        if top_corr:
            logger.info(f"[VIZ_HEATMAP] Strongest correlation: {top_corr['var1']} <-> {top_corr['var2']} = {top_corr['corr']:.4f}")
        
        # Log top 5 correlations
        for i, pair in enumerate(corr_pairs[:5], 1):
            logger.info(f"[VIZ_HEATMAP] Top {i}: {pair['var1']} <-> {pair['var2']} = {pair['corr']:.4f}")
        
        logger.info(f"[VIZ_HEATMAP] Chart saved: {filename}")
        
        interpretation = (
            f"This heatmap displays the correlation between all numeric variables in your dataset. "
            f"Values range from -1 (strong negative correlation) to +1 (strong positive correlation). "
        )
        
        if top_corr:
            interpretation += (
                f"The strongest correlation is between '{top_corr['var1']}' and '{top_corr['var2']}' "
                f"({top_corr['corr']:.3f}). "
            )
        
        interpretation += (
            f"Red indicates positive correlation (variables move together), "
            f"blue indicates negative correlation (variables move inversely). "
            f"This helps identify multicollinearity and relationships between metrics."
        )
        
        return {
            'path': chart_path,
            'interpretation': interpretation,
            'title': title
        }
    
    def generate_time_series_multiple(self, df: pd.DataFrame, date_col: str, 
                                     value_cols: List[str], title: str, 
                                     filename: str) -> Dict[str, Any]:
        """
        Generate multiple line charts for different metrics over time
        
        Args:
            df: DataFrame containing the data
            date_col: Column name for date
            value_cols: List of column names to plot
            title: Chart title
            filename: Output filename
            
        Returns:
            dict: Chart info including path and interpretation
        """
        fig, axes = plt.subplots(len(value_cols), 1, figsize=(14, 4*len(value_cols)))
        
        if len(value_cols) == 1:
            axes = [axes]
        
        plot_df = df.copy()
        if date_col in plot_df.columns:
            plot_df[date_col] = pd.to_datetime(plot_df[date_col], errors='coerce')
            plot_df = plot_df.sort_values(date_col)
        
        colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A994E']
        
        for idx, col in enumerate(value_cols):
            if col in plot_df.columns:
                ax = axes[idx]
                ax.plot(plot_df[date_col], plot_df[col], 
                       linewidth=2, color=colors[idx % len(colors)], 
                       marker='o', markersize=3)
                ax.set_title(f'{col} Over Time', fontsize=12, fontweight='bold')
                ax.set_xlabel(date_col, fontsize=10)
                ax.set_ylabel(col, fontsize=10)
                ax.grid(True, alpha=0.3)
                ax.tick_params(axis='x', rotation=45)
        
        plt.suptitle(title, fontsize=16, fontweight='bold', y=1.002)
        plt.tight_layout()
        
        chart_path = self._save_figure(fig, filename)
        
        interpretation = (
            f"These time-series charts show trends for {', '.join(value_cols)} over time. "
            f"Each subplot displays a different metric, allowing you to compare patterns and identify "
            f"how different factors evolve. Look for seasonal patterns, trends, and anomalies that "
            f"might affect retail performance."
        )
        
        return {
            'path': chart_path,
            'interpretation': interpretation,
            'title': title
        }
    
    def generate_inventory_analysis(self, df: pd.DataFrame, filename: str) -> Dict[str, Any]:
        """
        Generate comprehensive inventory analysis visualization
        Shows stockout, overstock, and optimal inventory distribution
        """
        logger.info("[VIZ_INVENTORY] Generating inventory analysis charts")
        
        fig = plt.figure(figsize=(18, 12))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        # 1. Stock Status Distribution
        ax1 = fig.add_subplot(gs[0, 0])
        if 'Stock_Status' in df.columns:
            stock_counts = df['Stock_Status'].value_counts()
            colors_status = {'Optimal': '#6A994E', 'Normal': '#A7C957', 
                           'Overstock': '#F18F01', 'Stockout': '#C73E1D'}
            ax1.pie(stock_counts.values, labels=stock_counts.index, autopct='%1.1f%%',
                   colors=[colors_status.get(x, '#999999') for x in stock_counts.index],
                   startangle=90)
            ax1.set_title('Inventory Status Distribution', fontsize=14, fontweight='bold')
            logger.info(f"[VIZ_INVENTORY] Stock status: {stock_counts.to_dict()}")
        
        # 2. Stockout Costs Over Time
        ax2 = fig.add_subplot(gs[0, 1])
        if 'Date' in df.columns and 'Stockout_Cost' in df.columns:
            df_temp = df.copy()
            df_temp['Date'] = pd.to_datetime(df_temp['Date'])
            stockout_by_date = df_temp.groupby('Date')['Stockout_Cost'].sum().sort_index()
            ax2.plot(stockout_by_date.index, stockout_by_date.values, 
                    linewidth=2, color='#C73E1D', marker='o', markersize=3)
            ax2.set_title('Stockout Costs Over Time', fontsize=14, fontweight='bold')
            ax2.set_xlabel('Date')
            ax2.set_ylabel('Stockout Cost ($)')
            ax2.grid(True, alpha=0.3)
            plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
            logger.info(f"[VIZ_INVENTORY] Total stockout cost: ${stockout_by_date.sum():,.2f}")
        
        # 3. Holding Costs by Category
        ax3 = fig.add_subplot(gs[1, 0])
        if 'Category' in df.columns and 'Holding_Cost' in df.columns:
            holding_by_cat = df.groupby('Category')['Holding_Cost'].sum().sort_values(ascending=False)
            ax3.barh(holding_by_cat.index, holding_by_cat.values, color='#F18F01', edgecolor='black')
            ax3.set_title('Total Holding Costs by Category', fontsize=14, fontweight='bold')
            ax3.set_xlabel('Holding Cost ($)')
            ax3.grid(True, alpha=0.3, axis='x')
            logger.info(f"[VIZ_INVENTORY] Top holding cost category: {holding_by_cat.index[0]} = ${holding_by_cat.values[0]:,.2f}")
        
        # 4. Stock-to-Sales Ratio Distribution
        ax4 = fig.add_subplot(gs[1, 1])
        if 'Stock_To_Sales_Ratio' in df.columns:
            stock_to_sales = df['Stock_To_Sales_Ratio'].dropna()
            stock_to_sales = stock_to_sales[(stock_to_sales > 0) & (stock_to_sales < 10)]  # Filter outliers
            ax4.hist(stock_to_sales, bins=30, color='#2E86AB', edgecolor='black', alpha=0.7)
            ax4.axvline(stock_to_sales.median(), color='red', linestyle='--', 
                       linewidth=2, label=f'Median: {stock_to_sales.median():.2f}')
            ax4.set_title('Stock-to-Sales Ratio Distribution', fontsize=14, fontweight='bold')
            ax4.set_xlabel('Stock-to-Sales Ratio')
            ax4.set_ylabel('Frequency')
            ax4.legend()
            ax4.grid(True, alpha=0.3)
            logger.info(f"[VIZ_INVENTORY] Median stock-to-sales ratio: {stock_to_sales.median():.2f}")
        
        # 5. Lost Sales by Store Type
        ax5 = fig.add_subplot(gs[2, 0])
        if 'Store_Type' in df.columns and 'Lost_Sales' in df.columns:
            lost_by_store = df.groupby('Store_Type')['Lost_Sales'].sum().sort_values(ascending=True)
            ax5.barh(lost_by_store.index, lost_by_store.values, color='#A23B72', edgecolor='black')
            ax5.set_title('Lost Sales by Store Type', fontsize=14, fontweight='bold')
            ax5.set_xlabel('Lost Sales (Units)')
            ax5.grid(True, alpha=0.3, axis='x')
            logger.info(f"[VIZ_INVENTORY] Total lost sales: {lost_by_store.sum():,.2f} units")
        
        # 6. Inventory Turnover by Category
        ax6 = fig.add_subplot(gs[2, 1])
        if 'Category' in df.columns and 'Inventory_Turnover' in df.columns:
            turnover_by_cat = df.groupby('Category')['Inventory_Turnover'].mean().sort_values(ascending=False)
            colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(turnover_by_cat)))
            ax6.bar(range(len(turnover_by_cat)), turnover_by_cat.values, 
                   color=colors, edgecolor='black')
            ax6.set_xticks(range(len(turnover_by_cat)))
            ax6.set_xticklabels(turnover_by_cat.index, rotation=45, ha='right')
            ax6.set_title('Average Inventory Turnover by Category', fontsize=14, fontweight='bold')
            ax6.set_ylabel('Inventory Turnover')
            ax6.grid(True, alpha=0.3, axis='y')
            logger.info(f"[VIZ_INVENTORY] Best turnover: {turnover_by_cat.index[0]} = {turnover_by_cat.values[0]:.2f}")
        
        plt.suptitle('Inventory Management Analysis', fontsize=18, fontweight='bold', y=0.995)
        
        chart_path = self._save_figure(fig, filename)
        logger.info(f"[VIZ_INVENTORY] Chart saved: {filename}")
        
        # Calculate key metrics
        total_stockout_cost = df['Stockout_Cost'].sum() if 'Stockout_Cost' in df.columns else 0
        total_holding_cost = df['Holding_Cost'].sum() if 'Holding_Cost' in df.columns else 0
        stockout_pct = (df['Stock_Status'] == 'Stockout').sum() / len(df) * 100 if 'Stock_Status' in df.columns else 0
        overstock_pct = (df['Stock_Status'] == 'Overstock').sum() / len(df) * 100 if 'Stock_Status' in df.columns else 0
        
        interpretation = (
            f"**Inventory Management Insights:**\n\n"
            f"• **Stockout Impact:** {stockout_pct:.1f}% of transactions experienced stockouts, "
            f"resulting in ${total_stockout_cost:,.2f} in lost sales\n"
            f"• **Overstock Issues:** {overstock_pct:.1f}% of inventory is overstocked, "
            f"tying up capital with ${total_holding_cost:,.2f} in holding costs\n"
            f"• **Action Items:** Focus on improving demand forecasting to reduce both stockouts and overstock situations. "
            f"Categories with low inventory turnover need attention for better stock management."
        )
        
        return {
            'path': chart_path,
            'interpretation': interpretation,
            'title': 'Inventory Management Analysis'
        }
    
    def generate_sales_decline_analysis(self, df: pd.DataFrame, filename: str) -> Dict[str, Any]:
        """
        Generate comprehensive sales decline analysis
        Shows factors contributing to sales decline: competition, promotions, economic factors
        """
        logger.info("[VIZ_SALES_DECLINE] Generating sales decline analysis")
        
        fig = plt.figure(figsize=(18, 12))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        # 1. Sales by Competition Level
        ax1 = fig.add_subplot(gs[0, 0])
        if 'Competition_Nearby' in df.columns and 'Revenue' in df.columns:
            sales_by_comp = df.groupby('Competition_Nearby')['Revenue'].mean().sort_index()
            colors_comp = ['#6A994E', '#F18F01', '#F18F01', '#C73E1D']
            ax1.bar(sales_by_comp.index, sales_by_comp.values, 
                   color=[colors_comp[int(x)] if x < len(colors_comp) else '#999999' for x in sales_by_comp.index],
                   edgecolor='black', linewidth=1.5)
            ax1.set_title('Average Revenue by Competition Level', fontsize=14, fontweight='bold')
            ax1.set_xlabel('Number of Competitors Nearby')
            ax1.set_ylabel('Average Revenue ($)')
            ax1.grid(True, alpha=0.3, axis='y')
            
            # Calculate impact
            if len(sales_by_comp) > 1:
                impact = (sales_by_comp.iloc[0] - sales_by_comp.iloc[-1]) / sales_by_comp.iloc[0] * 100
                logger.info(f"[VIZ_SALES_DECLINE] Competition impact: {impact:.1f}% revenue decrease")
        
        # 2. Promotion Effectiveness
        ax2 = fig.add_subplot(gs[0, 1])
        if 'Promotion_Type' in df.columns and 'Revenue' in df.columns:
            promo_revenue = df.groupby('Promotion_Type')['Revenue'].sum().sort_values(ascending=False)
            ax2.barh(promo_revenue.index, promo_revenue.values, color='#2E86AB', edgecolor='black')
            ax2.set_title('Total Revenue by Promotion Type', fontsize=14, fontweight='bold')
            ax2.set_xlabel('Total Revenue ($)')
            ax2.grid(True, alpha=0.3, axis='x')
            logger.info(f"[VIZ_SALES_DECLINE] Best promotion: {promo_revenue.index[0]} = ${promo_revenue.values[0]:,.2f}")
        
        # 3. Sales vs Fuel Price
        ax3 = fig.add_subplot(gs[1, 0])
        if 'Fuel_Price' in df.columns and 'Revenue' in df.columns:
            # Sample data for scatter plot to avoid overcrowding
            sample_df = df.sample(n=min(1000, len(df)), random_state=42)
            ax3.scatter(sample_df['Fuel_Price'], sample_df['Revenue'], 
                       alpha=0.5, s=30, color='#A23B72', edgecolors='black', linewidth=0.5)
            
            # Add trendline
            z = np.polyfit(df['Fuel_Price'].dropna(), df['Revenue'].dropna(), 1)
            p = np.poly1d(z)
            fuel_range = np.linspace(df['Fuel_Price'].min(), df['Fuel_Price'].max(), 100)
            ax3.plot(fuel_range, p(fuel_range), "r--", alpha=0.8, linewidth=2, label='Trend')
            
            ax3.set_title('Sales vs Fuel Price Correlation', fontsize=14, fontweight='bold')
            ax3.set_xlabel('Fuel Price ($/gallon)')
            ax3.set_ylabel('Revenue ($)')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            
            corr = df[['Fuel_Price', 'Revenue']].corr().iloc[0, 1]
            logger.info(f"[VIZ_SALES_DECLINE] Fuel price correlation: {corr:.3f}")
        
        # 4. Sales vs Unemployment Rate
        ax4 = fig.add_subplot(gs[1, 1])
        if 'Unemployment_Rate' in df.columns and 'Revenue' in df.columns:
            sample_df = df.sample(n=min(1000, len(df)), random_state=42)
            ax4.scatter(sample_df['Unemployment_Rate'], sample_df['Revenue'], 
                       alpha=0.5, s=30, color='#F18F01', edgecolors='black', linewidth=0.5)
            
            # Add trendline
            z = np.polyfit(df['Unemployment_Rate'].dropna(), df['Revenue'].dropna(), 1)
            p = np.poly1d(z)
            unemp_range = np.linspace(df['Unemployment_Rate'].min(), df['Unemployment_Rate'].max(), 100)
            ax4.plot(unemp_range, p(unemp_range), "r--", alpha=0.8, linewidth=2, label='Trend')
            
            ax4.set_title('Sales vs Unemployment Rate', fontsize=14, fontweight='bold')
            ax4.set_xlabel('Unemployment Rate (%)')
            ax4.set_ylabel('Revenue ($)')
            ax4.legend()
            ax4.grid(True, alpha=0.3)
            
            corr = df[['Unemployment_Rate', 'Revenue']].corr().iloc[0, 1]
            logger.info(f"[VIZ_SALES_DECLINE] Unemployment correlation: {corr:.3f}")
        
        # 5. Weekly Sales Trends
        ax5 = fig.add_subplot(gs[2, 0])
        if 'Week' in df.columns and 'Revenue' in df.columns:
            weekly_sales = df.groupby('Week')['Revenue'].sum().sort_index()
            ax5.plot(weekly_sales.index, weekly_sales.values, 
                    linewidth=2, color='#2E86AB', marker='o', markersize=4)
            ax5.set_title('Weekly Revenue Trends', fontsize=14, fontweight='bold')
            ax5.set_xlabel('Week of Year')
            ax5.set_ylabel('Total Revenue ($)')
            ax5.grid(True, alpha=0.3)
            
            # Identify peak and low weeks
            peak_week = weekly_sales.idxmax()
            low_week = weekly_sales.idxmin()
            logger.info(f"[VIZ_SALES_DECLINE] Peak week: {peak_week}, Low week: {low_week}")
        
        # 6. Forecast Accuracy Impact on Sales
        ax6 = fig.add_subplot(gs[2, 1])
        if 'Forecast_Accuracy' in df.columns and 'Profit' in df.columns:
            # Bin forecast accuracy
            df_temp = df.copy()
            df_temp['Accuracy_Bin'] = pd.cut(df_temp['Forecast_Accuracy'], 
                                             bins=[0, 0.6, 0.7, 0.8, 0.9, 1.0],
                                             labels=['<60%', '60-70%', '70-80%', '80-90%', '90%+'])
            
            profit_by_accuracy = df_temp.groupby('Accuracy_Bin', observed=True)['Profit'].mean().sort_index()
            
            colors_accuracy = ['#C73E1D', '#F18F01', '#FFD60A', '#A7C957', '#6A994E']
            ax6.bar(range(len(profit_by_accuracy)), profit_by_accuracy.values, 
                   color=colors_accuracy[:len(profit_by_accuracy)], edgecolor='black', linewidth=1.5)
            ax6.set_xticks(range(len(profit_by_accuracy)))
            ax6.set_xticklabels(profit_by_accuracy.index, rotation=45, ha='right')
            ax6.set_title('Profit by Forecast Accuracy', fontsize=14, fontweight='bold')
            ax6.set_ylabel('Average Profit ($)')
            ax6.grid(True, alpha=0.3, axis='y')
            logger.info(f"[VIZ_SALES_DECLINE] Forecast accuracy impact analyzed")
        
        plt.suptitle('Sales Decline Analysis: Key Contributing Factors', fontsize=18, fontweight='bold', y=0.995)
        
        chart_path = self._save_figure(fig, filename)
        logger.info(f"[VIZ_SALES_DECLINE] Chart saved: {filename}")
        
        # Calculate key insights
        avg_revenue = df['Revenue'].mean() if 'Revenue' in df.columns else 0
        
        interpretation = (
            f"**Sales Decline Insights:**\n\n"
            f"• **Competition Impact:** Stores with more nearby competitors show decreased revenue. "
            f"Strategic differentiation is needed in competitive markets\n"
            f"• **Economic Factors:** Higher fuel prices and unemployment rates correlate with lower sales, "
            f"indicating customer sensitivity to economic conditions\n"
            f"• **Promotion Effectiveness:** Some promotions significantly outperform others. "
            f"Focus resources on high-performing promotional strategies\n"
            f"• **Forecasting:** Better forecast accuracy (>80%) correlates with higher profitability, "
            f"highlighting the importance of accurate demand prediction"
        )
        
        return {
            'path': chart_path,
            'interpretation': interpretation,
            'title': 'Sales Decline Analysis'
        }
    
    def generate_comprehensive_dashboard(self, df: pd.DataFrame, filename: str) -> Dict[str, Any]:
        """
        Generate executive dashboard with key metrics
        """
        logger.info("[VIZ_DASHBOARD] Generating comprehensive executive dashboard")
        
        fig = plt.figure(figsize=(20, 14))
        gs = fig.add_gridspec(4, 3, hspace=0.35, wspace=0.3)
        
        # Calculate KPIs
        total_revenue = df['Revenue'].sum() if 'Revenue' in df.columns else 0
        total_profit = df['Profit'].sum() if 'Profit' in df.columns else 0
        avg_margin = df['Profit_Margin'].mean() if 'Profit_Margin' in df.columns else 0
        total_lost_sales = df['Lost_Sales'].sum() if 'Lost_Sales' in df.columns else 0
        avg_forecast_acc = df['Forecast_Accuracy'].mean() if 'Forecast_Accuracy' in df.columns else 0
        
        # 1. Revenue Trend
        ax1 = fig.add_subplot(gs[0, :2])
        if 'Date' in df.columns and 'Revenue' in df.columns:
            df_temp = df.copy()
            df_temp['Date'] = pd.to_datetime(df_temp['Date'])
            daily_revenue = df_temp.groupby('Date')['Revenue'].sum().sort_index()
            ax1.fill_between(daily_revenue.index, daily_revenue.values, alpha=0.3, color='#2E86AB')
            ax1.plot(daily_revenue.index, daily_revenue.values, linewidth=2, color='#2E86AB')
            ax1.set_title('Daily Revenue Trend', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Revenue ($)')
            ax1.grid(True, alpha=0.3)
            plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # 2. KPI Summary Box
        ax2 = fig.add_subplot(gs[0, 2])
        ax2.axis('off')
        kpi_text = (
            f"KEY PERFORMANCE INDICATORS\n"
            f"{'='*40}\n\n"
            f"Total Revenue: ${total_revenue:,.0f}\n"
            f"Total Profit: ${total_profit:,.0f}\n"
            f"Avg Profit Margin: {avg_margin:.1f}%\n\n"
            f"Lost Sales: {total_lost_sales:,.0f} units\n"
            f"Avg Forecast Accuracy: {avg_forecast_acc:.1%}\n\n"
            f"Stockout Rate: {(df['Stock_Status']=='Stockout').sum()/len(df)*100 if 'Stock_Status' in df.columns else 0:.1f}%\n"
            f"Overstock Rate: {(df['Stock_Status']=='Overstock').sum()/len(df)*100 if 'Stock_Status' in df.columns else 0:.1f}%"
        )
        ax2.text(0.1, 0.5, kpi_text, fontsize=11, verticalalignment='center',
                fontfamily='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # 3. Category Performance
        ax3 = fig.add_subplot(gs[1, 0])
        if 'Category' in df.columns and 'Revenue' in df.columns:
            cat_revenue = df.groupby('Category')['Revenue'].sum().sort_values(ascending=True)
            ax3.barh(cat_revenue.index, cat_revenue.values, color='#A23B72', edgecolor='black')
            ax3.set_title('Revenue by Category', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Revenue ($)')
            ax3.grid(True, alpha=0.3, axis='x')
        
        # 4. Store Type Performance
        ax4 = fig.add_subplot(gs[1, 1])
        if 'Store_Type' in df.columns and 'Profit' in df.columns:
            store_profit = df.groupby('Store_Type')['Profit'].sum()
            colors_store = ['#6A994E', '#F18F01', '#C73E1D']
            ax4.pie(store_profit.values, labels=store_profit.index, autopct='%1.1f%%',
                   colors=colors_store, startangle=90)
            ax4.set_title('Profit Distribution by Store Type', fontsize=12, fontweight='bold')
        
        # 5. Weekend vs Weekday
        ax5 = fig.add_subplot(gs[1, 2])
        if 'Is_Weekend' in df.columns and 'Revenue' in df.columns:
            weekend_revenue = df.groupby('Is_Weekend')['Revenue'].mean()
            labels = ['Weekday', 'Weekend']
            ax5.bar(labels, weekend_revenue.values, color=['#2E86AB', '#F18F01'], 
                   edgecolor='black', linewidth=1.5)
            ax5.set_title('Avg Revenue: Weekend vs Weekday', fontsize=12, fontweight='bold')
            ax5.set_ylabel('Average Revenue ($)')
            ax5.grid(True, alpha=0.3, axis='y')
        
        # 6. Promotion ROI
        ax6 = fig.add_subplot(gs[2, 0])
        if 'Promotion_Type' in df.columns and 'Profit' in df.columns:
            promo_profit = df.groupby('Promotion_Type')['Profit'].mean().sort_values(ascending=False)
            colors_promo = plt.cm.viridis(np.linspace(0.3, 0.9, len(promo_profit)))
            ax6.bar(range(len(promo_profit)), promo_profit.values, color=colors_promo, edgecolor='black')
            ax6.set_xticks(range(len(promo_profit)))
            ax6.set_xticklabels(promo_profit.index, rotation=45, ha='right')
            ax6.set_title('Avg Profit by Promotion', fontsize=12, fontweight='bold')
            ax6.set_ylabel('Average Profit ($)')
            ax6.grid(True, alpha=0.3, axis='y')
        
        # 7. Forecast Accuracy Distribution
        ax7 = fig.add_subplot(gs[2, 1])
        if 'Forecast_Accuracy' in df.columns:
            ax7.hist(df['Forecast_Accuracy'], bins=30, color='#6A994E', 
                    edgecolor='black', alpha=0.7)
            ax7.axvline(df['Forecast_Accuracy'].mean(), color='red', 
                       linestyle='--', linewidth=2, label=f"Mean: {df['Forecast_Accuracy'].mean():.2%}")
            ax7.set_title('Forecast Accuracy Distribution', fontsize=12, fontweight='bold')
            ax7.set_xlabel('Forecast Accuracy')
            ax7.set_ylabel('Frequency')
            ax7.legend()
            ax7.grid(True, alpha=0.3)
        
        # 8. Stock Status
        ax8 = fig.add_subplot(gs[2, 2])
        if 'Stock_Status' in df.columns:
            stock_counts = df['Stock_Status'].value_counts()
            colors_status = {'Optimal': '#6A994E', 'Normal': '#A7C957', 
                           'Overstock': '#F18F01', 'Stockout': '#C73E1D'}
            ax8.bar(range(len(stock_counts)), stock_counts.values,
                   color=[colors_status.get(x, '#999999') for x in stock_counts.index],
                   edgecolor='black', linewidth=1.5)
            ax8.set_xticks(range(len(stock_counts)))
            ax8.set_xticklabels(stock_counts.index, rotation=45, ha='right')
            ax8.set_title('Inventory Status Frequency', fontsize=12, fontweight='bold')
            ax8.set_ylabel('Count')
            ax8.grid(True, alpha=0.3, axis='y')
        
        # 9. Monthly Profit Trend
        ax9 = fig.add_subplot(gs[3, :])
        if 'Month' in df.columns and 'Profit' in df.columns:
            monthly_profit = df.groupby('Month')['Profit'].sum()
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                          'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            colors_monthly = ['#6A994E' if x > monthly_profit.mean() else '#F18F01' 
                            for x in monthly_profit.values]
            ax9.bar(monthly_profit.index, monthly_profit.values, color=colors_monthly, 
                   edgecolor='black', linewidth=1.5)
            ax9.axhline(monthly_profit.mean(), color='red', linestyle='--', 
                       linewidth=2, label=f'Average: ${monthly_profit.mean():,.0f}')
            ax9.set_xticks(monthly_profit.index)
            ax9.set_xticklabels([month_names[int(i)-1] for i in monthly_profit.index])
            ax9.set_title('Monthly Profit Performance', fontsize=14, fontweight='bold')
            ax9.set_ylabel('Total Profit ($)')
            ax9.legend()
            ax9.grid(True, alpha=0.3, axis='y')
        
        plt.suptitle('Executive Dashboard - Comprehensive Retail Analytics', 
                    fontsize=20, fontweight='bold', y=0.998)
        
        chart_path = self._save_figure(fig, filename)
        logger.info(f"[VIZ_DASHBOARD] Dashboard saved: {filename}")
        
        interpretation = (
            f"**Executive Summary:**\n\n"
            f"This dashboard provides a comprehensive view of retail performance across multiple dimensions. "
            f"Total revenue is ${total_revenue:,.0f} with an average profit margin of {avg_margin:.1f}%. "
            f"Key focus areas include improving forecast accuracy (currently {avg_forecast_acc:.1%}), "
            f"reducing lost sales ({total_lost_sales:,.0f} units), and optimizing inventory levels to minimize "
            f"both stockouts and overstock situations."
        )
        
        return {
            'path': chart_path,
            'interpretation': interpretation,
            'title': 'Executive Dashboard'
        }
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
            agg_dict = {sales_col: 'sum'}
            if profit_col:
                agg_dict[profit_col] = 'sum'
            
            store_perf = df.groupby(store_col).agg(agg_dict).sort_values(sales_col, ascending=True).head(15)  # Top 15 for readability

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
