"""
TEMPO NO2 Prediction Model Template
Uses processed archives to predict future NO2 levels
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

class NO2PredictionModel:
    """Predict NO2 levels using historical TEMPO data"""
    
    def __init__(self):
        self.model = None
        self.feature_columns = None
        self.scaler_params = None
        
    def load_data(self, full_archive_path, location_archive_path):
        """Load processed archives"""
        print("Loading data...")
        
        # Load full point-level data
        df_full = pd.read_csv(full_archive_path, parse_dates=['datetime'])
        
        # Load location statistics
        df_locations = pd.read_csv(location_archive_path)
        
        # Round coordinates to match
        df_full['lat_grid'] = (df_full['latitude'] / 0.05).round() * 0.05
        df_full['lon_grid'] = (df_full['longitude'] / 0.05).round() * 0.05
        
        # Merge location statistics as features
        df_merged = df_full.merge(
            df_locations[['latitude', 'longitude', 'mean_no2_trop', 'std_no2_trop', 
                         'mean_terrain_height', 'mean_surface_pressure']],
            left_on=['lat_grid', 'lon_grid'],
            right_on=['latitude', 'longitude'],
            suffixes=('', '_loc')
        )
        
        print(f"Loaded {len(df_merged):,} records")
        return df_merged
    
    def prepare_features(self, df):
        """Prepare feature matrix for modeling"""
        print("Preparing features...")
        
        # Define feature columns
        self.feature_columns = [
            # Temporal features
            'hour', 'day_of_year', 'month', 'day_of_week', 'is_weekend',
            'hour_sin', 'hour_cos', 'month_sin', 'month_cos',
            
            # Spatial features
            'latitude', 'longitude',
            
            # Atmospheric features
            'solar_zenith_angle', 'viewing_zenith_angle',
            'amf_geometric', 'scatter_angle',
            'surface_pressure_hPa', 'tropopause_pressure_hPa',
            'terrain_height_m', 'surface_albedo',
            'cloud_fraction',
            
            # Historical baseline features
            'mean_no2_trop', 'std_no2_trop',
            'mean_terrain_height', 'mean_surface_pressure'
        ]
        
        # Extract features and target
        X = df[self.feature_columns].copy()
        y = df['no2_troposphere'].copy()
        
        # Handle any missing values
        X = X.fillna(X.median())
        
        print(f"Feature matrix: {X.shape}")
        print(f"Target vector: {y.shape}")
        
        return X, y
    
    def train_model(self, X, y, test_size=0.2, model_type='random_forest'):
        """Train prediction model"""
        print(f"\nTraining {model_type} model...")
        
        # Time-based split (important for time series!)
        split_idx = int(len(X) * (1 - test_size))
        X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
        
        print(f"Training set: {len(X_train):,} samples")
        print(f"Test set: {len(X_test):,} samples")
        
        # Initialize model
        if model_type == 'random_forest':
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=20,
                min_samples_split=10,
                min_samples_leaf=5,
                random_state=42,
                n_jobs=-1,
                verbose=1
            )
        elif model_type == 'gradient_boosting':
            self.model = GradientBoostingRegressor(
                n_estimators=100,
                max_depth=10,
                learning_rate=0.1,
                random_state=42,
                verbose=1
            )
        
        # Train
        self.model.fit(X_train, y_train)
        
        # Evaluate
        y_pred_train = self.model.predict(X_train)
        y_pred_test = self.model.predict(X_test)
        
        # Metrics
        train_r2 = r2_score(y_train, y_pred_train)
        test_r2 = r2_score(y_test, y_pred_test)
        train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
        test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
        train_mae = mean_absolute_error(y_train, y_pred_train)
        test_mae = mean_absolute_error(y_test, y_pred_test)
        
        print("\n" + "="*60)
        print("MODEL PERFORMANCE")
        print("="*60)
        print(f"\nTraining Set:")
        print(f"  R² Score: {train_r2:.4f}")
        print(f"  RMSE: {train_rmse:.2e} molecules/cm²")
        print(f"  MAE: {train_mae:.2e} molecules/cm²")
        
        print(f"\nTest Set:")
        print(f"  R² Score: {test_r2:.4f}")
        print(f"  RMSE: {test_rmse:.2e} molecules/cm²")
        print(f"  MAE: {test_mae:.2e} molecules/cm²")
        
        # Feature importance
        if hasattr(self.model, 'feature_importances_'):
            self.print_feature_importance()
        
        return X_test, y_test, y_pred_test
    
    def print_feature_importance(self, top_n=15):
        """Print top feature importances"""
        importances = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print(f"\n📊 TOP {top_n} MOST IMPORTANT FEATURES:")
        print("-" * 60)
        for idx, row in importances.head(top_n).iterrows():
            print(f"  {row['feature']:30s} {row['importance']:.4f}")
    
    def predict_future(self, future_datetime, latitude, longitude, 
                      atmospheric_conditions):
        """
        Predict NO2 for future time and location
        
        Parameters:
        -----------
        future_datetime : datetime
            Target prediction time
        latitude, longitude : float
            Target location
        atmospheric_conditions : dict
            Expected atmospheric conditions:
            - solar_zenith_angle
            - viewing_zenith_angle
            - surface_pressure_hPa
            - cloud_fraction
            - etc.
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train_model() first.")
        
        # Extract temporal features
        hour = future_datetime.hour
        month = future_datetime.month
        day_of_year = future_datetime.timetuple().tm_yday
        day_of_week = future_datetime.weekday()
        is_weekend = 1 if day_of_week >= 5 else 0
        
        # Cyclic encoding
        hour_sin = np.sin(2 * np.pi * hour / 24)
        hour_cos = np.cos(2 * np.pi * hour / 24)
        month_sin = np.sin(2 * np.pi * month / 12)
        month_cos = np.cos(2 * np.pi * month / 12)
        
        # Build feature vector
        features = {
            'hour': hour,
            'day_of_year': day_of_year,
            'month': month,
            'day_of_week': day_of_week,
            'is_weekend': is_weekend,
            'hour_sin': hour_sin,
            'hour_cos': hour_cos,
            'month_sin': month_sin,
            'month_cos': month_cos,
            'latitude': latitude,
            'longitude': longitude,
            **atmospheric_conditions
        }
        
        # Create DataFrame with correct column order
        X_pred = pd.DataFrame([features])[self.feature_columns]
        
        # Predict
        prediction = self.model.predict(X_pred)[0]
        
        return prediction


# =============================================================================
# EXAMPLE USAGE
# =============================================================================

if __name__ == "__main__":
    
    # Initialize model
    predictor = NO2PredictionModel()
    
    # Load processed data
    df = predictor.load_data(
        full_archive_path='tempo_no2_full_archive_enhanced.csv',
        location_archive_path='tempo_no2_location_timeseries.csv'
    )
    
    # Prepare features
    X, y = predictor.prepare_features(df)
    
    # Train model
    X_test, y_test, y_pred = predictor.train_model(X, y, test_size=0.2, 
                                                    model_type='random_forest')
    
    # Example prediction for future
    print("\n" + "="*60)
    print("EXAMPLE FUTURE PREDICTION")
    print("="*60)
    
    from datetime import datetime
    
    future_time = datetime(2025, 9, 25, 14, 0, 0)  # Sept 25, 2025, 2 PM
    target_lat = 40.0  # Example latitude
    target_lon = -75.0  # Example longitude
    
    # Expected atmospheric conditions (use climatology or weather forecast)
    conditions = {
        'solar_zenith_angle': 30.0,
        'viewing_zenith_angle': 20.0,
        'amf_geometric': 2.5,
        'scatter_angle': 120.0,
        'surface_pressure_hPa': 1013.0,
        'tropopause_pressure_hPa': 250.0,
        'terrain_height_m': 100.0,
        'surface_albedo': 0.15,
        'cloud_fraction': 0.1,
        'mean_no2_trop': 5e15,  # Historical mean for this location
        'std_no2_trop': 2e15,   # Historical std for this location
        'mean_terrain_height': 100.0,
        'mean_surface_pressure': 1013.0
    }
    
    predicted_no2 = predictor.predict_future(future_time, target_lat, target_lon, conditions)
    
    print(f"\nPrediction for:")
    print(f"  Time: {future_time}")
    print(f"  Location: ({target_lat}°, {target_lon}°)")
    print(f"  Predicted NO2: {predicted_no2:.2e} molecules/cm²")
    
    print("\n✅ Model training and prediction complete!")
