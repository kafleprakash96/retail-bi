"""
Data Processing Service
Handles CSV parsing, in-memory dataframe storage, and data analysis
"""
import pandas as pd
import numpy as np
from django.core.cache import cache
from typing import Dict, Any, Optional
import logging

# Configure logger
logger = logging.getLogger(__name__)


class DataFrameCache:
    """
    In-memory storage for parsed dataframes.
    Uses Django's cache framework (default: in-memory cache)
    """
    CACHE_TIMEOUT = 3600 * 24  # 24 hours
    
    @staticmethod
    def store_dataframe(csv_id: int, df: pd.DataFrame) -> None:
        """Store dataframe in cache with CSV ID as key"""
        cache_key = f'dataframe_{csv_id}'
        cache.set(cache_key, df, DataFrameCache.CACHE_TIMEOUT)
        logger.info(f"[DATA_CACHE] Stored dataframe for CSV ID {csv_id} - Shape: {df.shape}, Memory: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")
        logger.info(f"[DATA_CACHE] Stored dataframe for CSV ID {csv_id} - Shape: {df.shape}, Memory: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")
    
    @staticmethod
    def get_dataframe(csv_id: int) -> Optional[pd.DataFrame]:
        """Retrieve dataframe from cache"""
        cache_key = f'dataframe_{csv_id}'
        return cache.get(cache_key)
    
    @staticmethod
    def clear_dataframe(csv_id: int) -> None:
        """Remove dataframe from cache"""
        cache_key = f'dataframe_{csv_id}'
        cache.delete(cache_key)


class CSVProcessor:
    """
    Handles CSV parsing and data extraction
    """
    
    @staticmethod
    def parse_csv(file_path: str) -> pd.DataFrame:
        """
        Parse CSV file and return pandas DataFrame
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            pd.DataFrame: Parsed dataframe
        """
        logger.info(f"[CSV_PARSE] Starting CSV parsing: {file_path}")
        try:
            df = pd.read_csv(file_path)
            logger.info(f"[CSV_PARSE] Successfully loaded CSV - Rows: {len(df)}, Columns: {len(df.columns)}")
            logger.info(f"[CSV_PARSE] Column names: {df.columns.tolist()}")
            logger.info(f"[CSV_PARSE] Data types: {df.dtypes.to_dict()}")
            
            # Convert date columns if they exist
            date_columns = ['Date', 'date', 'DATE']
            for col in date_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                    logger.info(f"[CSV_PARSE] Converted '{col}' to datetime - Range: {df[col].min()} to {df[col].max()}")
            
            # Log missing values
            missing_counts = df.isnull().sum()
            if missing_counts.sum() > 0:
                logger.warning(f"[CSV_PARSE] Missing values detected: {missing_counts[missing_counts > 0].to_dict()}")
            else:
                logger.info("[CSV_PARSE] No missing values detected")
            
            return df
        except Exception as e:
            logger.error(f"[CSV_PARSE] Error parsing CSV: {str(e)}")
            raise ValueError(f"Error parsing CSV: {str(e)}")
    
    @staticmethod
    def get_metadata(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Extract metadata from dataframe
        
        Args:
            df: pandas DataFrame
            
        Returns:
            dict: Metadata including columns, row count, etc.
        """
        metadata = {
            'columns': df.columns.tolist(),
            'row_count': len(df),
            'dtypes': df.dtypes.astype(str).to_dict(),
            'numeric_columns': df.select_dtypes(include=[np.number]).columns.tolist(),
            'categorical_columns': df.select_dtypes(include=['object']).columns.tolist(),
        }
        logger.info(f"[METADATA] Extracted metadata - Numeric cols: {len(metadata['numeric_columns'])}, Categorical cols: {len(metadata['categorical_columns'])}")
        return metadata
    
    @staticmethod
    def get_summary_statistics(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate summary statistics for numeric columns
        
        Args:
            df: pandas DataFrame
            
        Returns:
            dict: Summary statistics
        """
        logger.info("[STATISTICS] Calculating summary statistics for numeric columns")
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.empty:
            logger.warning("[STATISTICS] No numeric columns found for statistical analysis")
            return {}
        
        stats = {
            'mean': numeric_df.mean().to_dict(),
            'std': numeric_df.std().to_dict(),
            'min': numeric_df.min().to_dict(),
            'max': numeric_df.max().to_dict(),
            'median': numeric_df.median().to_dict(),
        }
        
        logger.info(f"[STATISTICS] Calculated statistics for {len(numeric_df.columns)} numeric columns")
        for col in numeric_df.columns:
            logger.info(f"[STATISTICS] {col}: Mean={stats['mean'][col]:.2f}, Median={stats['median'][col]:.2f}, Std={stats['std'][col]:.2f}")
        
        return stats
    
    @staticmethod
    def get_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate correlation matrix for numeric columns
        
        Args:
            df: pandas DataFrame
            
        Returns:
            pd.DataFrame: Correlation matrix
        """
        numeric_df = df.select_dtypes(include=[np.number])
        if numeric_df.empty or len(numeric_df.columns) < 2:
            return pd.DataFrame()
        
        return numeric_df.corr()
