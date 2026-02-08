from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from backend.models import AirQualityResponse, Location, Measurements, InsightRequest
from backend.data_collector import DataCollector
from backend.model_trainer import ModelTrainer
from backend.rag import RAGSystem
from backend.config import CITIES, POLLUTANTS
import os
from dotenv import load_dotenv
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("NASA_API")

load_dotenv()

app = FastAPI(title="NASA Air Quality API", version="1.0.0")

# Initialize components
# We initialize them lazily or global to avoid re-init on every request
collector = DataCollector()
trainer = ModelTrainer()
rag = RAGSystem()

# CORS Configuration
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Welcome to the NASA Air Quality API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/cities")
async def get_cities():
    return {"cities": list(CITIES.keys())}

@app.post("/collect/{city_name}")
async def collect_data(city_name: str, background_tasks: BackgroundTasks):
    """Trigger data collection for a city in the background"""
    if city_name not in CITIES:
        raise HTTPException(status_code=404, detail="City not found")
    
    def task():
        logger.info(f"Starting data collection for {city_name}")
        dataset = collector.create_dataset(city_name, days_back=7)
        if not dataset.empty:
            filename = collector.save_dataset(city_name, dataset)
            rag.add_dataset_to_rag(city_name, filename)
            logger.info(f"Data collection completed for {city_name}")
        else:
            logger.warning(f"No data collected for {city_name}")

    background_tasks.add_task(task)
    return {"message": f"Data collection started for {city_name}"}

@app.get("/air-quality", response_model=AirQualityResponse)
async def get_air_quality(lat: float, lng: float):
    """
    Get current air quality. 
    In a real scenario, this would query the DB or live source.
    For now, we will return a mock response or latest data if available in RAG.
    """
    # Simply mocking for now to verify connectivity, as realtime data collection is complex
    # You would typically query your 'realtime_db' or cache here.
    
    import random
    
    return {
        "location": {
            "lat": lat,
            "lng": lng,
            "name": f"Location {lat:.2f}, {lng:.2f}",
            "zipCode": "00000" 
        },
        "measurements": {
            "aqi": random.uniform(20, 150),
            "pm25": random.uniform(5, 50),
            "pm10": random.uniform(10, 80),
            "no2": random.uniform(5, 40),
            "o3": random.uniform(20, 60),
            "co": random.uniform(0.1, 2.0),
            "so2": random.uniform(0, 10)
        },
        "source": "NASA_API_Backend",
        "timestamp": datetime.now().isoformat(),
        "dataAvailable": True
    }

@app.post("/insights")
async def generate_insights(request: InsightRequest):
    """Generate professional AI insights based on data"""
    try:
        insights = rag.generate_insights(
            city=request.city,
            pollutant=request.pollutant,
            current_data=request.current_data
        )
        return {"insights": insights}
    except Exception as e:
        logger.error(f"Insight generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/tempo")
async def get_tempo_data(lat: float, lng: float):
    """Get TEMPO satellite data (simulated or real if implemented)"""
    # This matches the structure expected by the frontend
    import random
    return {
        "satellite": "TEMPO",
        "timestamp": datetime.now().isoformat(),
        "location": {"latitude": lat, "longitude": lng},
        "measurements": {
            "no2_column": random.uniform(0, 10),
            "o3_column": random.uniform(0, 10),
            "cloud_fraction": random.uniform(0, 1)
        },
        "data_source": "NASA_TEMPO_Simulated_Backend"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
