import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.preprocessing import StandardScaler
import pickle
import os
from config import POLLUTANTS, MODELS_DIR

class ModelTrainer:
    def __init__(self):
        os.makedirs(MODELS_DIR, exist_ok=True)
        self.models = {}
        self.scalers = {}
    
    def prepare_features(self, df):
        """Prepare features for training"""
        # Select feature columns
        feature_cols = [col for col in df.columns if col.startswith('sat_') or 
                       col in ['temperature_2m', 'wind_speed', 'u_component_of_wind_10m', 'v_component_of_wind_10m']]
        
        # Add temporal features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
        
        feature_cols.extend(['hour', 'day_of_week', 'month'])
        
        # Add lag features for pollutants
        for pollutant in POLLUTANTS:
            if pollutant in df['parameter'].values:
                pollutant_data = df[df['parameter'] == pollutant].copy()
                if len(pollutant_data) > 1:
                    pollutant_data = pollutant_data.sort_values('timestamp')
                    pollutant_data[f'{pollutant}_lag1'] = pollutant_data['value'].shift(1)
                    df = df.merge(pollutant_data[['timestamp', f'{pollutant}_lag1']], 
                                on='timestamp', how='left')
                    feature_cols.append(f'{pollutant}_lag1')
        
        return df, feature_cols
    
    def train_model(self, city_name, pollutant, dataset_path):
        """Train model for specific city and pollutant"""
        df = pd.read_csv(dataset_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Filter for specific pollutant
        pollutant_data = df[df['parameter'] == pollutant].copy()
        
        if len(pollutant_data) < 10:
            print(f"Insufficient data for {city_name} - {pollutant}")
            return None
        
        # Prepare features
        pollutant_data, feature_cols = self.prepare_features(pollutant_data)
        pollutant_data = pollutant_data.dropna()
        
        if len(pollutant_data) < 5:
            print(f"Insufficient clean data for {city_name} - {pollutant}")
            return None
        
        # Prepare X and y
        X = pollutant_data[feature_cols].fillna(0)
        y = pollutant_data['value']
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )
        
        # Train model
        model = RandomForestRegressor(n_estimators=50, random_state=42, n_jobs=-1)
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        # Save model and scaler
        model_key = f"{city_name}_{pollutant}".replace(' ', '_')
        model_path = f"{MODELS_DIR}/{model_key}_model.pkl"
        scaler_path = f"{MODELS_DIR}/{model_key}_scaler.pkl"
        
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        with open(scaler_path, 'wb') as f:
            pickle.dump(scaler, f)
        
        # Store feature columns
        feature_path = f"{MODELS_DIR}/{model_key}_features.pkl"
        with open(feature_path, 'wb') as f:
            pickle.dump(feature_cols, f)
        
        self.models[model_key] = model
        self.scalers[model_key] = scaler
        
        print(f"Model trained for {city_name} - {pollutant}: R²={r2:.3f}, RMSE={rmse:.3f}")
        return model, r2, rmse
    
    def predict(self, city_name, pollutant, features):
        """Make prediction using trained model"""
        model_key = f"{city_name}_{pollutant}".replace(' ', '_')
        
        # Load model if not in memory
        if model_key not in self.models:
            try:
                model_path = f"{MODELS_DIR}/{model_key}_model.pkl"
                scaler_path = f"{MODELS_DIR}/{model_key}_scaler.pkl"
                
                with open(model_path, 'rb') as f:
                    self.models[model_key] = pickle.load(f)
                with open(scaler_path, 'rb') as f:
                    self.scalers[model_key] = pickle.load(f)
            except:
                return None
        
        # Scale features and predict
        scaler = self.scalers[model_key]
        model = self.models[model_key]
        
        features_scaled = scaler.transform([features])
        prediction = model.predict(features_scaled)[0]
        
        return prediction