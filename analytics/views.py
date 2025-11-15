"""
Views for the analytics application
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.conf import settings
from django.http import HttpResponse, FileResponse
from pathlib import Path
from datetime import datetime
import os
import logging
import pandas as pd

from .models import CSVFile
from .forms import CSVUploadForm
from .services.data_processor import CSVProcessor, DataFrameCache
from .services.visualizer import ChartGenerator

# Configure logger
logger = logging.getLogger(__name__)


def home(request):
    """Home page with list of uploaded files"""
    csv_files = CSVFile.objects.all()[:10]
    return render(request, 'analytics/home.html', {'csv_files': csv_files})


def upload_csv(request):
    """
    Handle CSV file upload
    - Save file metadata to database
    - Parse CSV with pandas
    - Store dataframe in cache (not database)
    """
    if request.method == 'POST':
        logger.info("[UPLOAD] CSV upload initiated")
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = form.save(commit=False)
            uploaded_file = form.cleaned_data['file_path']
            
            # Set basic metadata
            csv_file.file_name = uploaded_file.name
            csv_file.file_size = uploaded_file.size
            
            logger.info(f"[UPLOAD] File: {csv_file.file_name}, Size: {csv_file.file_size} bytes ({csv_file.file_size / 1024:.2f} KB)")
            
            try:
                # Save file temporarily to get the path
                csv_file.save()
                logger.info(f"[UPLOAD] Saved file with ID: {csv_file.id}")
                
                # Parse CSV with pandas
                file_path = csv_file.file_path.path
                df = CSVProcessor.parse_csv(file_path)
                
                # Update metadata from parsed data
                metadata = CSVProcessor.get_metadata(df)
                csv_file.columns = metadata['columns']
                csv_file.row_count = metadata['row_count']
                csv_file.save()
                
                logger.info(f"[UPLOAD] Metadata updated - Columns: {len(csv_file.columns)}, Rows: {csv_file.row_count}")
                
                # Store dataframe in memory cache
                DataFrameCache.store_dataframe(csv_file.id, df)
                
                logger.info(f"[UPLOAD] Upload completed successfully for CSV ID: {csv_file.id}")
                messages.success(request, f'Successfully uploaded {csv_file.file_name}')
                return redirect('analytics:dashboard', csv_id=csv_file.id)
                
            except Exception as e:
                # Clean up if parsing fails
                logger.error(f"[UPLOAD] Error processing CSV: {str(e)}", exc_info=True)
                if csv_file.id:
                    csv_file.delete()
                    logger.info(f"[UPLOAD] Cleaned up failed upload (deleted CSV ID: {csv_file.id})")
                messages.error(request, f'Error processing CSV: {str(e)}')
                return redirect('analytics:upload')
        else:
            logger.warning(f"[UPLOAD] Form validation failed: {form.errors}")
    else:
        form = CSVUploadForm()
    
    return render(request, 'analytics/upload.html', {'form': form})


def dashboard(request, csv_id):
    """
    Display dashboard with file info and data preview
    """
    csv_file = get_object_or_404(CSVFile, id=csv_id)
    df = DataFrameCache.get_dataframe(csv_id)
    
    if df is None:
        messages.warning(request, 'Data not found in cache. Please re-upload the file.')
        return redirect('analytics:upload')
    
    # Get summary statistics
    stats = CSVProcessor.get_summary_statistics(df)
    metadata = CSVProcessor.get_metadata(df)
    
    # Get first 10 rows for preview
    preview_data = df.head(10).to_html(classes='table table-striped table-bordered', 
                                       index=False, border=0)
    
    context = {
        'csv_file': csv_file,
        'stats': stats,
        'metadata': metadata,
        'preview_data': preview_data,
    }
    
    return render(request, 'analytics/dashboard.html', context)


def charts_view(request, csv_id):
    """
    Generate and display exactly 5 core visualizations for retail data
    """
    logger.info(f"[CHARTS] Starting visualization generation for CSV ID: {csv_id}")
    csv_file = get_object_or_404(CSVFile, id=csv_id)
    df = DataFrameCache.get_dataframe(csv_id)
    
    if df is None:
        logger.warning(f"[CHARTS] Data not found in cache for CSV ID: {csv_id}")
        messages.warning(request, 'Data not found in cache. Please re-upload the file.')
        return redirect('analytics:upload')
    
    logger.info(f"[CHARTS] Retrieved dataframe - Shape: {df.shape}, Columns: {df.columns.tolist()}")
    
    # Initialize chart generator
    static_charts_dir = Path(settings.BASE_DIR) / 'analytics' / 'static' / 'analytics' / 'charts'
    chart_gen = ChartGenerator(str(static_charts_dir))
    
    charts = []
    
    # Get numeric columns for analysis
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    date_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
    
    logger.info(f"[CHARTS] Column analysis - Numeric: {numeric_cols}, Date: {date_cols}")
    
    # === VISUALIZATION 1: Weekly Sales Over Time (Line Chart) ===
    if date_cols and 'Weekly_Sales' in df.columns:
        logger.info("[CHARTS] === VISUALIZATION 1: Weekly Sales Trend (Line Chart) ===")
        date_col = date_cols[0]
        chart = chart_gen.generate_line_chart(
            df, date_col, 'Weekly_Sales',
            'Weekly Sales Trend Over Time',
            f'viz1_sales_trend_{csv_id}.png'
        )
        charts.append(chart)
        logger.info("[CHARTS] Visualization 1 completed")
    else:
        logger.warning("[CHARTS] Skipped Visualization 1: Missing date column or Weekly_Sales")
    
    # === VISUALIZATION 2: Sales by Store (Bar Chart) ===
    if 'Store' in df.columns and 'Weekly_Sales' in df.columns:
        logger.info("[CHARTS] === VISUALIZATION 2: Sales by Store (Bar Chart) ===")
        chart = chart_gen.generate_bar_chart(
            df, 'Store', 'Weekly_Sales',
            'Total Sales by Store',
            f'viz2_sales_by_store_{csv_id}.png',
            agg_func='sum'
        )
        charts.append(chart)
        logger.info("[CHARTS] Visualization 2 completed")
    else:
        logger.warning("[CHARTS] Skipped Visualization 2: Missing Store or Weekly_Sales")
    
    # === VISUALIZATION 3: Temperature vs Sales (Scatter Plot) ===
    if 'Temperature' in df.columns and 'Weekly_Sales' in df.columns:
        logger.info("[CHARTS] === VISUALIZATION 3: Temperature vs Sales (Scatter Plot) ===")
        chart = chart_gen.generate_scatter_plot(
            df, 'Temperature', 'Weekly_Sales',
            'Impact of Temperature on Weekly Sales',
            f'viz3_temp_vs_sales_{csv_id}.png',
            add_trendline=True
        )
        charts.append(chart)
        logger.info("[CHARTS] Visualization 3 completed")
    else:
        logger.warning("[CHARTS] Skipped Visualization 3: Missing Temperature or Weekly_Sales")
    
    # === VISUALIZATION 4: Holiday vs Non-Holiday Sales (Bar Chart) ===
    if 'Holiday_Flag' in df.columns and 'Weekly_Sales' in df.columns:
        logger.info("[CHARTS] === VISUALIZATION 4: Holiday Comparison (Bar Chart) ===")
        chart = chart_gen.generate_bar_chart(
            df, 'Holiday_Flag', 'Weekly_Sales',
            'Sales Comparison: Holiday vs Non-Holiday',
            f'viz4_holiday_comparison_{csv_id}.png',
            agg_func='mean'
        )
        charts.append(chart)
        logger.info("[CHARTS] Visualization 4 completed")
    else:
        logger.warning("[CHARTS] Skipped Visualization 4: Missing Holiday_Flag or Weekly_Sales")
    
    # === VISUALIZATION 5: Correlation Heatmap ===
    if len(numeric_cols) >= 2:
        logger.info("[CHARTS] === VISUALIZATION 5: Correlation Heatmap ===")
        chart = chart_gen.generate_heatmap(
            df,
            'Correlation Matrix - Key Business Metrics',
            f'viz5_correlation_heatmap_{csv_id}.png'
        )
        if chart['path']:
            charts.append(chart)
            logger.info("[CHARTS] Visualization 5 completed")
        else:
            logger.warning("[CHARTS] Visualization 5 failed to generate")
    else:
        logger.warning(f"[CHARTS] Skipped Visualization 5: Insufficient numeric columns ({len(numeric_cols)})")
    
    # === BONUS: New Column Analysis (if Promotion_Type exists) ===
    if 'Promotion_Type' in df.columns and 'Weekly_Sales' in df.columns:
        logger.info("[CHARTS] === BONUS VISUALIZATION: Promotion Type Analysis ===")
        logger.info("[CHARTS] New column 'Promotion_Type' detected - demonstrating extensibility")
        chart = chart_gen.generate_bar_chart(
            df, 'Promotion_Type', 'Weekly_Sales',
            '🆕 Sales by Promotion Type (New Column Demo)',
            f'viz_bonus_promotion_impact_{csv_id}.png',
            agg_func='mean'
        )
        charts.append(chart)
        logger.info("[CHARTS] Bonus visualization completed")
    
    logger.info(f"[CHARTS] Total visualizations generated: {len(charts)}")
    logger.info(f"[CHARTS] Visualization generation completed for CSV ID: {csv_id}")
    
    context = {
        'csv_file': csv_file,
        'charts': charts,
        'has_bonus_viz': 'Promotion_Type' in df.columns
    }
    
    return render(request, 'analytics/charts.html', context)


def metrics_view(request, csv_id):
    """
    Display detailed metrics and summary statistics
    """
    csv_file = get_object_or_404(CSVFile, id=csv_id)
    df = DataFrameCache.get_dataframe(csv_id)
    
    if df is None:
        messages.warning(request, 'Data not found in cache. Please re-upload the file.')
        return redirect('analytics:upload')
    
    # Get comprehensive statistics
    stats = CSVProcessor.get_summary_statistics(df)
    correlation_matrix = CSVProcessor.get_correlation_matrix(df)
    
    # Convert correlation matrix to HTML table
    corr_html = None
    if not correlation_matrix.empty:
        corr_html = correlation_matrix.to_html(classes='table table-striped table-bordered', 
                                               border=0)
    
    context = {
        'csv_file': csv_file,
        'stats': stats,
        'corr_html': corr_html,
    }
    
    return render(request, 'analytics/metrics.html', context)


def download_chart(request, csv_id, chart_type):
    """
    Download chart as PNG or PDF
    """
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    import io
    
    csv_file = get_object_or_404(CSVFile, id=csv_id)
    
    # Find the chart file
    static_charts_dir = Path(settings.BASE_DIR) / 'analytics' / 'static' / 'analytics' / 'charts'
    
    # Look for chart files matching the type
    chart_files = list(static_charts_dir.glob(f'{chart_type}*{csv_id}.png'))
    
    if not chart_files:
        messages.error(request, 'Chart not found')
        return redirect('analytics:charts', csv_id=csv_id)
    
    chart_path = chart_files[0]
    
    # Check format
    format_type = request.GET.get('format', 'png')
    
    if format_type == 'pdf':
        # Generate PDF
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        
        # Add title
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, height - 50, f"Chart: {chart_type.replace('_', ' ').title()}")
        p.setFont("Helvetica", 10)
        p.drawString(50, height - 70, f"File: {csv_file.file_name}")
        p.drawString(50, height - 85, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        # Add image
        img = ImageReader(str(chart_path))
        img_width = width - 100
        img_height = height - 200
        p.drawImage(img, 50, 50, width=img_width, height=img_height, preserveAspectRatio=True)
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{chart_type}_{csv_id}.pdf"'
        return response
    else:
        # Return PNG
        return FileResponse(
            open(chart_path, 'rb'),
            content_type='image/png',
            as_attachment=True,
            filename=f'{chart_type}_{csv_id}.png'
        )


def ml_forecast_view(request, csv_id):
    """
    Generate and display ML sales forecast
    """
    from .services.ml_predictor import SalesPredictor
    from datetime import datetime
    
    csv_file = get_object_or_404(CSVFile, id=csv_id)
    df = DataFrameCache.get_dataframe(csv_id)
    
    if df is None:
        messages.warning(request, 'Data not found in cache. Please re-upload the file.')
        return redirect('analytics:upload')
    
    # Initialize predictor
    predictor = SalesPredictor()
    
    # Generate forecast
    static_charts_dir = Path(settings.BASE_DIR) / 'analytics' / 'static' / 'analytics' / 'charts'
    
    n_future = int(request.GET.get('periods', 10))
    forecast = predictor.generate_forecast_chart(
        df,
        str(static_charts_dir),
        f'ml_forecast_{csv_id}_{datetime.now().strftime("%Y%m%d")}.png',
        n_future=n_future
    )
    
    context = {
        'csv_file': csv_file,
        'forecast': forecast,
    }
    
    return render(request, 'analytics/ml_forecast.html', context)


def comprehensive_retail_dashboard(request, csv_id):
    """
    Problem 1: Declining Sales Analysis (5 visualizations)
    Problem 2: Inventory Mismanagement (5 visualizations)
    Total: 10 clean, focused visualizations
    """
    logger.info(f"[COMPREHENSIVE_DASHBOARD] Starting dashboard generation for CSV ID: {csv_id}")
    csv_file = get_object_or_404(CSVFile, id=csv_id)
    df = DataFrameCache.get_dataframe(csv_id)
    
    if df is None:
        logger.warning(f"[COMPREHENSIVE_DASHBOARD] Data not found in cache for CSV ID: {csv_id}")
        messages.warning(request, 'Data not found in cache. Please re-upload the file.')
        return redirect('analytics:upload')
    
    logger.info(f"[COMPREHENSIVE_DASHBOARD] Retrieved dataframe - Shape: {df.shape}")
    logger.info(f"[COMPREHENSIVE_DASHBOARD] Available columns: {df.columns.tolist()}")
    
    # Initialize chart generator
    static_charts_dir = Path(settings.BASE_DIR) / 'analytics' / 'static' / 'analytics' / 'charts'
    chart_gen = ChartGenerator(str(static_charts_dir))
    
    # Prepare lists for two problem categories
    sales_charts = []  # Problem 1: Declining Sales
    inventory_charts = []  # Problem 2: Inventory Mismanagement
    
    # ============================================================================
    # PROBLEM 1: DECLINING SALES ANALYSIS - 5 VISUALIZATIONS
    # ============================================================================
    
    logger.info("[SALES ANALYSIS] === PROBLEM 1: DECLINING SALES - 5 VISUALIZATIONS ===")
    
    try:
        # SALES VIZ 1: Weekly/Daily Sales Trend with Moving Average
        sales_charts.append(chart_gen.generate_sales_trend_chart(
            df, csv_id, 
            title="Sales Decline Detection: Trend Analysis with Moving Average"
        ))
        logger.info("[SALES] Viz 1: Sales Trend - Complete")
        
        # SALES VIZ 2: Store/Region Performance Comparison
        sales_charts.append(chart_gen.generate_store_performance_chart(
            df, csv_id,
            title="Underperforming Stores: Revenue & Profit Comparison"
        ))
        logger.info("[SALES] Viz 2: Store Performance - Complete")
        
        # SALES VIZ 3: Holiday Impact on Sales
        sales_charts.append(chart_gen.generate_holiday_impact_chart(
            df, csv_id,
            title="Holiday Impact: Sales Boost Analysis"
        ))
        logger.info("[SALES] Viz 3: Holiday Impact - Complete")
        
        # SALES VIZ 4: External Factors (Fuel Price, CPI, Unemployment)
        sales_charts.append(chart_gen.generate_external_factors_chart(
            df, csv_id,
            title="External Factors: Economic Impact on Sales"
        ))
        logger.info("[SALES] Viz 4: External Factors - Complete")
        
        # SALES VIZ 5: Product Category Performance
        sales_charts.append(chart_gen.generate_category_performance_chart(
            df, csv_id,
            title="Category Analysis: Best vs Worst Performers"
        ))
        logger.info("[SALES] Viz 5: Category Performance - Complete")
        
    except Exception as e:
        logger.error(f"[SALES] Error generating sales visualizations: {str(e)}", exc_info=True)
    
    # ============================================================================
    # PROBLEM 2: INVENTORY MISMANAGEMENT - 5 VISUALIZATIONS
    # ============================================================================
    
    logger.info("[INVENTORY ANALYSIS] === PROBLEM 2: INVENTORY MISMANAGEMENT - 5 VISUALIZATIONS ===")
    
    try:
        # INVENTORY VIZ 1: Stockout vs Overstock Analysis
        inventory_charts.append(chart_gen.generate_stockout_overstock_chart(
            df, csv_id,
            title="Inventory Issues: Stockouts vs Overstock by Category"
        ))
        logger.info("[INVENTORY] Viz 1: Stockout/Overstock - Complete")
        
        # INVENTORY VIZ 2: Lost Sales Due to Stockouts
        inventory_charts.append(chart_gen.generate_lost_sales_chart(
            df, csv_id,
            title="Revenue Loss: Impact of Stockouts Across Stores"
        ))
        logger.info("[INVENTORY] Viz 2: Lost Sales - Complete")
        
        # INVENTORY VIZ 3: Forecast Accuracy Analysis
        inventory_charts.append(chart_gen.generate_forecast_accuracy_chart(
            df, csv_id,
            title="Demand Forecasting: Accuracy by Category"
        ))
        logger.info("[INVENTORY] Viz 3: Forecast Accuracy - Complete")
        
        # INVENTORY VIZ 4: Inventory Cost Analysis
        inventory_charts.append(chart_gen.generate_inventory_cost_chart(
            df, csv_id,
            title="Inventory Costs: Holding vs Stockout Costs"
        ))
        logger.info("[INVENTORY] Viz 4: Inventory Costs - Complete")
        
        # INVENTORY VIZ 5: Optimal vs Problematic Inventory Distribution
        inventory_charts.append(chart_gen.generate_inventory_distribution_chart(
            df, csv_id,
            title="Inventory Health: Optimal vs Problem Stock Levels"
        ))
        logger.info("[INVENTORY] Viz 5: Inventory Distribution - Complete")
        
    except Exception as e:
        logger.error(f"[INVENTORY] Error generating inventory visualizations: {str(e)}", exc_info=True)
    
    # Filter out None values from charts
    sales_charts = [c for c in sales_charts if c is not None]
    inventory_charts = [c for c in inventory_charts if c is not None]
    
    logger.info(f"[COMPREHENSIVE_DASHBOARD] Generated {len(sales_charts)} sales visualizations")
    logger.info(f"[COMPREHENSIVE_DASHBOARD] Generated {len(inventory_charts)} inventory visualizations")
    
    context = {
        'csv_file': csv_file,
        'sales_charts': sales_charts,
        'inventory_charts': inventory_charts,
        'total_sales_charts': len(sales_charts),
        'total_inventory_charts': len(inventory_charts),
    }
    
    return render(request, 'analytics/comprehensive_dashboard.html', context)






