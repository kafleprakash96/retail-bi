"""
Machine Learning Prediction Service
Implements Linear Regression for sales forecasting
"""
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Dict, Any, Optional
import warnings
warnings.filterwarnings('ignore')


class SalesPredictor:
    """
    Sales prediction using Linear Regression
    """
    
    def __init__(self):
        """Initialize the predictor"""
        self.model = LinearRegression()
        self.is_trained = False
        self.feature_columns = []
        self.target_column = 'Weekly_Sales'
    
    def prepare_data(self, df: pd.DataFrame, target_col: str = 'Weekly_Sales') -> tuple:
        """
        Prepare data for training
        
        Args:
            df: DataFrame with sales data
            target_col: Name of target column
            
        Returns:
            tuple: (X, y, feature_names)
        """
        # Select numeric columns for features
        numeric_df = df.select_dtypes(include=[np.number])
        
        # Remove target column from features if it exists
        if target_col in numeric_df.columns:
            y = numeric_df[target_col]
            X = numeric_df.drop(columns=[target_col])
        else:
            # Try to find sales-related column
            sales_cols = [col for col in numeric_df.columns if 'sale' in col.lower()]
            if sales_cols:
                target_col = sales_cols[0]
                y = numeric_df[target_col]
                X = numeric_df.drop(columns=[target_col])
            else:
                # Use last column as target
                y = numeric_df.iloc[:, -1]
                X = numeric_df.iloc[:, :-1]
        
        # Remove rows with NaN
        mask = ~(X.isna().any(axis=1) | y.isna())
        X = X[mask]
        y = y[mask]
        
        self.feature_columns = X.columns.tolist()
        self.target_column = target_col if isinstance(target_col, str) else y.name
        
        return X, y, self.feature_columns
    
    def train(self, df: pd.DataFrame, test_size: float = 0.2) -> Dict[str, Any]:
        """
        Train the linear regression model
        
        Args:
            df: DataFrame with training data
            test_size: Proportion of data to use for testing
            
        Returns:
            dict: Training metrics and results
        """
        # Prepare data
        X, y, features = self.prepare_data(df)
        
        if len(X) < 10:
            return {
                'success': False,
                'error': 'Not enough data for training (minimum 10 rows required)'
            }
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Train model
        self.model.fit(X_train, y_train)
        self.is_trained = True
        
        # Make predictions
        y_pred_train = self.model.predict(X_train)
        y_pred_test = self.model.predict(X_test)
        
        # Calculate metrics
        train_r2 = r2_score(y_train, y_pred_train)
        test_r2 = r2_score(y_test, y_pred_test)
        train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
        test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
        
        return {
            'success': True,
            'train_r2': train_r2,
            'test_r2': test_r2,
            'train_rmse': train_rmse,
            'test_rmse': test_rmse,
            'features': features,
            'coefficients': dict(zip(features, self.model.coef_)),
            'intercept': self.model.intercept_,
            'n_samples': len(X),
            'n_train': len(X_train),
            'n_test': len(X_test)
        }
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Make predictions using trained model
        
        Args:
            X: DataFrame with features
            
        Returns:
            np.ndarray: Predictions
        """
        if not self.is_trained:
            raise ValueError("Model has not been trained yet")
        
        return self.model.predict(X)
    
    def generate_forecast_chart(self, df: pd.DataFrame, static_dir: str, 
                                filename: str, n_future: int = 10) -> Dict[str, Any]:
        """
        Generate sales forecast visualization
        
        Args:
            df: DataFrame with historical data
            static_dir: Directory to save chart
            n_future: Number of future periods to forecast
            filename: Output filename
            
        Returns:
            dict: Chart info with interpretation
        """
        # Train model
        training_results = self.train(df)
        
        if not training_results['success']:
            return {
                'success': False,
                'error': training_results['error']
            }
        
        # Prepare data for visualization
        X, y, _ = self.prepare_data(df)
        
        # Make predictions on existing data
        y_pred = self.predict(X)
        
        # Generate future predictions (simple approach - use mean of features)
        future_X = pd.DataFrame([X.mean()] * n_future, columns=X.columns)
        future_pred = self.predict(future_X)
        
        # Create visualization
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Plot 1: Actual vs Predicted
        ax1.scatter(range(len(y)), y, alpha=0.6, label='Actual Sales', color='#2E86AB', s=50)
        ax1.plot(range(len(y_pred)), y_pred, color='#A23B72', linewidth=2, 
                label='Predicted Sales', alpha=0.8)
        ax1.set_title('Actual vs Predicted Sales', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Sample Index', fontsize=12)
        ax1.set_ylabel(self.target_column, fontsize=12)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Forecast
        historical_indices = range(len(y))
        future_indices = range(len(y), len(y) + n_future)
        
        ax2.plot(historical_indices, y, color='#2E86AB', linewidth=2, 
                label='Historical Sales', marker='o', markersize=4)
        ax2.plot(future_indices, future_pred, color='#F18F01', linewidth=2, 
                label='Forecasted Sales', linestyle='--', marker='s', markersize=6)
        ax2.axvline(x=len(y)-1, color='red', linestyle=':', alpha=0.5, label='Forecast Start')
        ax2.set_title(f'Sales Forecast (Next {n_future} Periods)', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Time Period', fontsize=12)
        ax2.set_ylabel(self.target_column, fontsize=12)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Save figure
        filepath = Path(static_dir) / filename
        fig.savefig(filepath, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        # Generate interpretation
        avg_forecast = np.mean(future_pred)
        avg_historical = np.mean(y)
        trend = "increase" if avg_forecast > avg_historical else "decrease"
        percent_change = abs((avg_forecast - avg_historical) / avg_historical * 100)
        
        interpretation = (
            f"This forecast uses Linear Regression to predict future {self.target_column}. "
            f"The model achieved an R² score of {training_results['test_r2']:.3f} on test data, "
            f"meaning it explains {training_results['test_r2']*100:.1f}% of the variance. "
            f"The forecast suggests sales will {trend} by approximately {percent_change:.1f}% "
            f"over the next {n_future} periods. "
            f"RMSE: {training_results['test_rmse']:.2f}. "
            f"Use these predictions as a guide, considering external factors that may affect actual outcomes."
        )
        
        return {
            'success': True,
            'path': f'analytics/charts/{filename}',
            'interpretation': interpretation,
            'title': 'Sales Forecast - Linear Regression Model',
            'metrics': training_results,
            'future_predictions': future_pred.tolist(),
            'avg_forecast': avg_forecast
        }
