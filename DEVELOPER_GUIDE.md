# 🚀 SEPPA - Developer Quick Reference

## Quick Start Commands

### Backend (Python)

```bash
# Setup environment
python setup.py

# Run Streamlit app
streamlit run app.py

# Manual data collection
python -c "from data_collector import DataCollector; dc = DataCollector(); dc.create_dataset('Los Angeles', days_back=7)"

# Train a model
python -c "from model_trainer import ModelTrainer; mt = ModelTrainer(); mt.train_model('Los Angeles', 'PM2.5', 'data/Los_Angeles_dataset.csv')"
```

### Frontend (Next.js)

```bash
cd seppa-main/seppa-main

# Install dependencies
npm install

# Development mode
npm run dev

# Production build
npm run build
npm start
```

### TEMPO Data Processing

```bash
cd "New folder"

# Run full processing pipeline
python run_processing.py

# Validate processed data
python validate_data.py
```

---

## Environment Variables Reference

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAQ_API_KEY` | OpenAQ ground station API | ✅ |
| `OPENAI_API_KEY` | OpenAI for RAG enhancements | ⭕ |
| `GEE_SERVICE_ACCOUNT` | Google Earth Engine account | ✅ |
| `GEE_PRIVATE_KEY` | GEE authentication key | ✅ |
| `EPA_AIRNOW_API_KEY` | EPA air quality data | ✅ |
| `OPENWEATHER_API_KEY` | Weather data | ⭕ |
| `NASA_TEMPO_API_KEY` | NASA TEMPO satellite access | ⭕ |

---

## API Endpoints Quick Reference

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/air-quality` | GET | `lat`, `lng` | Current AQI data |
| `/api/tempo` | GET | `lat`, `lng`, `date` | TEMPO satellite data |
| `/api/forecast` | GET | `lat`, `lng`, `hours` | Predictions |
| `/api/historical` | GET | `lat`, `lng`, `days` | Historical data |
| `/api/health-alerts` | GET | `lat`, `lng` | Health advisories |

---

## Key Python Classes

### DataCollector

```python
from data_collector import DataCollector

collector = DataCollector()

# Collect satellite data
sat_data = collector.get_satellite_data('Los Angeles', '2025-01-01', '2025-01-09')

# Collect ground station data
ground_data = collector.get_ground_data('Los Angeles', '2025-01-01', '2025-01-09')

# Create combined dataset
dataset = collector.create_dataset('Los Angeles', days_back=30)

# Save dataset
filename = collector.save_dataset('Los Angeles', dataset)
```

### ModelTrainer

```python
from model_trainer import ModelTrainer

trainer = ModelTrainer()

# Train model
model, r2, rmse = trainer.train_model('Los Angeles', 'PM2.5', 'data/Los_Angeles_dataset.csv')

# Make prediction
prediction = trainer.predict('Los Angeles', 'PM2.5', feature_vector)
```

### RAGSystem

```python
from rag_system import RAGSystem

rag = RAGSystem()

# Add data to vector store
rag.add_dataset_to_rag('Los Angeles', 'data/Los_Angeles_dataset.csv')

# Query similar conditions
results = rag.query_similar_conditions('Los Angeles', 'PM2.5', {'temp': 25, 'wind': 5})

# Generate insights
insights = rag.generate_insights('Los Angeles', 'PM2.5')
```

---

## TEMPO Data Quality Thresholds

| Parameter | Threshold | ATBD Reference |
|-----------|-----------|----------------|
| Cloud Fraction | < 0.2 | Section 4.1 |
| Main QA Flag | = 0 (Good) | Section 4.1 |
| Geometric AMF | < 6 | Section 3.1.3.1 |
| Solar Zenith Angle | < 70° | Section 4.1 |
| Snow/Ice Fraction | < 0.5 | Section 4.1 |

---

## City Coordinates

| City | Longitude | Latitude | Bounding Box |
|------|-----------|----------|--------------|
| Los Angeles | -118.2437 | 34.0522 | [-118.5, 33.8, -117.9, 34.3] |
| New York | -74.0060 | 40.7128 | [-74.3, 40.5, -73.7, 40.9] |
| Mexico City | -99.1332 | 19.4326 | [-99.4, 19.2, -98.8, 19.6] |
| Toronto | -79.3832 | 43.6532 | [-79.7, 43.4, -79.0, 43.8] |
| Houston | -95.3698 | 29.7604 | [-95.7, 29.5, -95.0, 30.0] |
| Phoenix | -112.0740 | 33.4484 | [-112.4, 33.2, -111.7, 33.7] |

---

## AQI Levels

| AQI | Level | Color | Health Message |
|-----|-------|-------|----------------|
| 0-50 | Good | 🟢 Green | Enjoy outdoor activities |
| 51-100 | Moderate | 🟡 Yellow | Unusually sensitive should limit outdoor |
| 101-150 | USG | 🟠 Orange | Sensitive groups should limit outdoor |
| 151-200 | Unhealthy | 🔴 Red | Everyone should limit outdoor |
| 201-300 | Very Unhealthy | 🟣 Purple | Avoid outdoor activities |
| 301+ | Hazardous | 🟤 Maroon | Stay indoors |

---

## Common Troubleshooting

| Issue | Solution |
|-------|----------|
| GEE Authentication Error | Run `earthengine authenticate` |
| ChromaDB Lock Error | Delete `chroma_db/.lock` file |
| Model Not Found | Train model first with `train_model()` |
| API Key Error | Check `.env` file configuration |
| Port Already in Use | Use `streamlit run app.py --server.port 8502` |

---

## File Paths

```python
# Data storage
DATA_DIR = "data"
MODELS_DIR = "models"
CHROMA_DB_PATH = "chroma_db"

# Dataset naming
dataset_path = f"data/{city_name.replace(' ', '_')}_dataset.csv"

# Model naming
model_path = f"models/{city}_{pollutant}_model.pkl"
scaler_path = f"models/{city}_{pollutant}_scaler.pkl"
```

---

*Quick Reference v1.0 | January 2026*
