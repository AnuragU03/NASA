import os
from dotenv import load_dotenv

# Load environment variables from the root directory
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

# API Keys
OPENAQ_API_KEY = os.getenv("OPENAQ_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# GEE Configuration
GEE_SERVICE_ACCOUNT = os.getenv("GEE_SERVICE_ACCOUNT", "")
GEE_PRIVATE_KEY = os.getenv("GEE_PRIVATE_KEY", "")

# Database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")
CHROMA_DB_PATH = os.path.join(BASE_DIR, "chroma_db")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(CHROMA_DB_PATH, exist_ok=True)

# Cities Configuration (simplified for API usage if needed, or kept as reference)
CITIES = {
    'Los Angeles': {'coords': [-118.2437, 34.0522], 'bbox': [-118.5, 33.8, -117.9, 34.3]},
    'New York': {'coords': [-74.0060, 40.7128], 'bbox': [-74.3, 40.5, -73.7, 40.9]},
    'Mexico City': {'coords': [-99.1332, 19.4326], 'bbox': [-99.4, 19.2, -98.8, 19.6]},
    'Toronto': {'coords': [-79.3832, 43.6532], 'bbox': [-79.7, 43.4, -79.0, 43.8]},
    'Houston': {'coords': [-95.3698, 29.7604], 'bbox': [-95.7, 29.5, -95.0, 30.0]},
    'Phoenix': {'coords': [-112.0740, 33.4484], 'bbox': [-112.4, 33.2, -111.7, 33.7]}
}

# Model Parameters
POLLUTANTS = ['PM2.5', 'NO2', 'O3', 'SO2']
FORECAST_HOURS = 24
