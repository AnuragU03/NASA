import ee
import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
from backend.config import CITIES, OPENAQ_API_KEY, POLLUTANTS, DATA_DIR
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataCollector:
    def __init__(self):
        try:
            ee.Initialize()
        except Exception as e:
            logger.warning(f"GEE initialization failed: {e}. transformTempoData might fail.")
        
    def get_satellite_data(self, city_name, start_date, end_date):
        """Fetch TEMPO and Sentinel-5P data"""
        if city_name not in CITIES:
            logger.error(f"City {city_name} not found in configuration.")
            return {}

        city = CITIES[city_name]
        try:
            bbox = ee.Geometry.Rectangle(city['bbox'])
            
            # Sentinel-5P collections
            no2 = ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_NO2') \
                .select('NO2_column_number_density') \
                .filterDate(start_date, end_date) \
                .filterBounds(bbox) \
                .filter(ee.Filter.lt('CLOUD_FRACTION', 0.3))
            
            o3 = ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_O3') \
                .select('O3_column_number_density') \
                .filterDate(start_date, end_date) \
                .filterBounds(bbox)
            
            so2 = ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_SO2') \
                .select('SO2_column_number_density') \
                .filterDate(start_date, end_date) \
                .filterBounds(bbox)
            
            # Convert to surface concentrations
            def convert_to_surface(image, mw, height=1000):
                return image.multiply(mw).multiply(1e6).divide(height)
            
            no2_surface = convert_to_surface(no2.mean(), 46.0055).rename('NO2')
            o3_surface = convert_to_surface(o3.mean(), 48.00).rename('O3')
            so2_surface = convert_to_surface(so2.mean(), 64.066).rename('SO2')
            
            # Meteorological data
            era5 = ee.ImageCollection('ECMWF/ERA5_LAND/HOURLY') \
                .filterDate(start_date, end_date) \
                .filterBounds(bbox) \
                .select(['temperature_2m', 'u_component_of_wind_10m', 'v_component_of_wind_10m'])
            
            def add_wind_speed(image):
                u = image.select('u_component_of_wind_10m')
                v = image.select('v_component_of_wind_10m')
                wind_speed = u.pow(2).add(v.pow(2)).sqrt().rename('wind_speed')
                return image.addBands(wind_speed)
            
            met_data = era5.map(add_wind_speed).mean()
            
            # Combine all data
            combined = ee.Image.cat([no2_surface, o3_surface, so2_surface, met_data]).clip(bbox)
            
            # Sample at city center
            point = ee.Geometry.Point(city['coords'])
            values = combined.sample(point, 1000).first().getInfo()['properties']
            
            return values
        except Exception as e:
            logger.error(f"Error fetching satellite data: {e}")
            return {}
    
    def get_ground_data(self, city_name, start_date, end_date):
        """Fetch OpenAQ ground station data"""
        if city_name not in CITIES:
            return pd.DataFrame()

        city = CITIES[city_name]
        bbox = city['bbox']
        
        # Get locations
        url = "https://api.openaq.org/v2/locations"
        params = {
            'coordinates': f"{bbox[1]},{bbox[0]},{bbox[3]},{bbox[2]}",
            'limit': 50,
            'api_key': OPENAQ_API_KEY
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                logger.error(f"OpenAQ Locations API Error: {response.status_code}")
                return pd.DataFrame()

            locations = response.json().get('results', [])
            
            measurements = []
            for loc in locations[:5]:  # Limit to 5 locations
                loc_id = loc['id']
                meas_url = "https://api.openaq.org/v2/measurements"
                meas_params = {
                    'location_id': loc_id,
                    'date_from': start_date,
                    'date_to': end_date,
                    'limit': 100,
                    'api_key': OPENAQ_API_KEY
                }
                
                meas_response = requests.get(meas_url, params=meas_params, timeout=10)
                if meas_response.status_code == 200:
                    data = meas_response.json().get('results', [])
                    for item in data:
                        measurements.append({
                            'timestamp': item['date']['utc'],
                            'parameter': item['parameter'],
                            'value': item['value'],
                            'latitude': item['coordinates']['latitude'],
                            'longitude': item['coordinates']['longitude'],
                            'city': city_name
                        })
            
            return pd.DataFrame(measurements)
        
        except Exception as e:
            logger.error(f"Error fetching ground data: {e}")
            return pd.DataFrame()
    
    def create_dataset(self, city_name, days_back=30):
        """Create combined dataset"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        start_str = start_date.strftime('%Y-%m-%d')
        end_str = end_date.strftime('%Y-%m-%d')
        
        # Get satellite data
        sat_data = self.get_satellite_data(city_name, start_str, end_str)
        
        # Get ground data
        ground_data = self.get_ground_data(city_name, start_str, end_str)
        
        # Combine data
        if not ground_data.empty:
            # Add satellite features to ground data
            for key, value in sat_data.items():
                ground_data[f'sat_{key}'] = value
            
            ground_data['timestamp'] = pd.to_datetime(ground_data['timestamp'])
            ground_data = ground_data.dropna()
        else:
             logger.warning(f"No ground data found for {city_name}")

        return ground_data
    
    def save_dataset(self, city_name, dataset):
        """Save dataset to file"""
        if dataset.empty:
            return None
        filename = os.path.join(DATA_DIR, f"{city_name.replace(' ', '_')}_dataset.csv")
        dataset.to_csv(filename, index=False)
        return filename
