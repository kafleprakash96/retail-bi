"""
Cron Jobs for scheduled tasks
Requires django-crontab
"""
from django.core.management.base import BaseCommand
from analytics.models import CSVFile
from analytics.services.data_processor import CSVProcessor, DataFrameCache
from analytics.services.visualizer import ChartGenerator
from analytics.services.ml_predictor import SalesPredictor
from django.conf import settings
from pathlib import Path
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Run nightly analysis on latest CSV file'
    
    def handle(self, *args, **options):
        """
        Execute nightly analysis job
        """
        self.stdout.write(self.style.SUCCESS(
            f'Starting nightly analysis at {datetime.now()}'
        ))
        
        try:
            # Get latest CSV file
            latest_csv = CSVFile.objects.first()
            
            if not latest_csv:
                self.stdout.write(self.style.WARNING('No CSV files found'))
                self._log_result('No CSV files available', success=False)
                return
            
            self.stdout.write(f'Processing file: {latest_csv.file_name}')
            
            # Load dataframe from file (not cache, as it might have expired)
            df = CSVProcessor.parse_csv(latest_csv.file_path.path)
            
            # Store in cache
            DataFrameCache.store_dataframe(latest_csv.id, df)
            
            # Initialize chart generator
            static_dir = Path(settings.BASE_DIR) / 'analytics' / 'static' / 'analytics' / 'charts'
            chart_gen = ChartGenerator(str(static_dir))
            
            # Generate summary report
            stats = CSVProcessor.get_summary_statistics(df)
            
            # Run ML prediction if possible
            try:
                predictor = SalesPredictor()
                forecast = predictor.generate_forecast_chart(
                    df, 
                    str(static_dir),
                    f'nightly_forecast_{latest_csv.id}.png',
                    n_future=7
                )
                
                if forecast['success']:
                    self.stdout.write(self.style.SUCCESS('Forecast generated successfully'))
                else:
                    self.stdout.write(self.style.WARNING(f"Forecast failed: {forecast.get('error')}"))
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'ML prediction error: {str(e)}'))
            
            # Log success
            result_message = (
                f"Successfully processed {latest_csv.file_name} - "
                f"{latest_csv.row_count} rows analyzed"
            )
            self._log_result(result_message, success=True, csv_id=latest_csv.id)
            
            self.stdout.write(self.style.SUCCESS(result_message))
            
        except Exception as e:
            error_msg = f'Error during nightly analysis: {str(e)}'
            self.stdout.write(self.style.ERROR(error_msg))
            self._log_result(error_msg, success=False)
            logger.error(error_msg, exc_info=True)
    
    def _log_result(self, message: str, success: bool, csv_id: int = None):
        """
        Log analysis result to file
        """
        log_dir = Path(settings.BASE_DIR) / 'analysis_logs'
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f'nightly_analysis_{datetime.now().strftime("%Y%m")}.log'
        
        with open(log_file, 'a') as f:
            status = 'SUCCESS' if success else 'FAILED'
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            csv_info = f' (CSV ID: {csv_id})' if csv_id else ''
            f.write(f'[{timestamp}] {status}{csv_info}: {message}\n')
