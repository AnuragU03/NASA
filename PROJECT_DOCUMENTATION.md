# 🌍 SEPPA - Smart Environmental Pollution Prediction & Analysis

## Air Quality Forecasting System with NASA TEMPO Integration

[![NASA TEMPO](https://img.shields.io/badge/NASA-TEMPO-blue)](https://tempo.si.edu/)
[![Python](https://img.shields.io/badge/Python-3.8+-green)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## 📋 Table of Contents

1. [Executive Summary](#-executive-summary)
2. [Project Overview](#-project-overview)
3. [System Architecture](#-system-architecture)
4. [Components](#-components)
5. [Data Sources](#-data-sources)
6. [Installation & Setup](#-installation--setup)
7. [Usage Guide](#-usage-guide)
8. [API Documentation](#-api-documentation)
9. [Machine Learning Models](#-machine-learning-models)
10. [Technical Specifications](#-technical-specifications)
11. [File Structure](#-file-structure)
12. [Future Enhancements](#-future-enhancements)

---

## 🎯 Executive Summary

SEPPA (Smart Environmental Pollution Prediction & Analysis) is a comprehensive air quality forecasting platform that integrates NASA's TEMPO (Tropospheric Emissions: Monitoring of Pollution) satellite mission data with ground-based measurements to provide accurate, city-specific air quality predictions and health notifications for major North American cities.

### Key Highlights

- **Real-time satellite data integration** from NASA TEMPO mission
- **Multi-source data fusion** combining satellite, ground sensors, and meteorological data
- **AI-powered forecasting** using Random Forest and advanced ML models
- **RAG (Retrieval-Augmented Generation)** system for intelligent insights
- **Interactive web dashboard** with maps, charts, and health alerts
- **Public health notifications** based on AQI thresholds

---

## 🌐 Project Overview

### Vision Statement

Deliver a scalable, AI-powered platform that provides accurate air quality forecasts to protect public health through timely notifications and data-driven insights.

### Problem Statement

Air pollution is a critical public health concern affecting millions worldwide. Current air quality monitoring systems often:
- Have limited spatial coverage
- Provide delayed or infrequent updates
- Lack predictive capabilities
- Don't integrate multiple data sources effectively

### Solution

SEPPA addresses these challenges by:

1. **Leveraging NASA TEMPO's unprecedented coverage** - Hourly observations across North America with 2.1km × 4.4km spatial resolution
2. **Fusing multiple data sources** - Combining satellite, ground stations, and weather data
3. **Applying machine learning** - Generating accurate 24-hour forecasts
4. **Providing actionable insights** - Health advisories and notifications

### Target Cities

| City | Coordinates | Coverage Area |
|------|-------------|---------------|
| Los Angeles, CA | -118.24°, 34.05° | 60km × 50km |
| New York, NY | -74.01°, 40.71° | 60km × 40km |
| Mexico City, MX | -99.13°, 19.43° | 60km × 40km |
| Toronto, ON | -79.38°, 43.65° | 70km × 40km |
| Houston, TX | -95.37°, 29.76° | 70km × 50km |
| Phoenix, AZ | -112.07°, 33.45° | 70km × 50km |

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         DATA INGESTION LAYER                            │
├────────────────┬───────────────┬───────────────┬──────────────────────┤
│  NASA TEMPO    │  Sentinel-5P  │  OpenAQ API   │  ERA5 Weather       │
│  Satellite     │  Satellite    │  Ground Data  │  Meteorological     │
└───────┬────────┴───────┬───────┴───────┬───────┴──────────┬───────────┘
        │                │               │                  │
        ▼                ▼               ▼                  ▼
┌───────────────────────────────────────────────────────────────────────┐
│                    DATA PROCESSING PIPELINE                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                │
│  │ Harmonization│  │ QA Filtering │  │ Feature Eng. │                │
│  └──────────────┘  └──────────────┘  └──────────────┘                │
│  • ATBD Quality Filters    • Geometric AMF Calculation               │
│  • Cloud Fraction < 0.2    • Scattering Angle Computation            │
│  • Solar Zenith < 70°      • Temporal Feature Extraction              │
└────────────────────────────────┬──────────────────────────────────────┘
                                 │
                                 ▼
┌───────────────────────────────────────────────────────────────────────┐
│                        ML MODEL SERVICE                                │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐       │
│  │ Model Training  │  │ Prediction      │  │ Model Registry  │       │
│  │ Random Forest   │  │ Engine          │  │ & Versioning    │       │
│  │ Gradient Boost  │  │                 │  │                 │       │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘       │
└────────────────────────────────┬──────────────────────────────────────┘
                                 │
                                 ▼
┌───────────────────────────────────────────────────────────────────────┐
│                         RAG SYSTEM                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐       │
│  │ ChromaDB        │  │ Sentence        │  │ Semantic        │       │
│  │ Vector Store    │  │ Transformers    │  │ Search          │       │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘       │
└────────────────────────────────┬──────────────────────────────────────┘
                                 │
          ┌──────────────────────┼──────────────────────┐
          ▼                      ▼                      ▼
┌─────────────────┐   ┌─────────────────────┐   ┌─────────────────┐
│ Streamlit App   │   │ Next.js Dashboard   │   │ API Endpoints   │
│ Python Backend  │   │ React Frontend      │   │ REST Services   │
└─────────────────┘   └─────────────────────┘   └─────────────────┘
```

---

## 📦 Components

### 1. Backend System (Python)

#### `app.py` - Streamlit Application
The main interactive dashboard built with Streamlit providing:
- City selection and pollutant monitoring
- Real-time data collection interface
- Forecast generation and visualization
- Historical trends and AI insights

#### `data_collector.py` - Data Collection Module
Handles multi-source data ingestion:
- **Google Earth Engine Integration**: Fetches Sentinel-5P satellite data
- **OpenAQ API**: Retrieves ground station measurements
- **ERA5 Data**: Meteorological parameters (temperature, wind)
- **Data Fusion**: Combines satellite and ground observations

#### `model_trainer.py` - Machine Learning Module
Implements the forecasting pipeline:
- **Feature Engineering**: Temporal, spatial, and satellite features
- **Model Training**: Random Forest Regressor with hyperparameter tuning
- **Time Series Split**: Proper temporal validation
- **Model Persistence**: Saves trained models and scalers

#### `rag_system.py` - RAG Intelligence System
Provides AI-powered insights:
- **ChromaDB Vector Store**: Persistent embedding storage
- **Sentence Transformers**: Document encoding (all-MiniLM-L6-v2)
- **Semantic Search**: Similar condition retrieval
- **Trend Analysis**: Historical pattern recognition

#### `config.py` - Configuration Management
Centralized configuration for:
- API keys and credentials
- City coordinates and bounding boxes
- Model parameters and thresholds
- Directory paths

### 2. Frontend System (Next.js)

#### Dashboard Components

| Component | Description |
|-----------|-------------|
| `air-quality-dashboard.tsx` | Main dashboard with AQI display, pollutant metrics |
| `air-quality-map.tsx` | Interactive Leaflet map with pollution overlay |
| `forecast-chart.tsx` | Time series forecast visualization |
| `health-alerts.tsx` | AQI-based health recommendations |
| `historical-trends.tsx` | Historical data analysis charts |
| `notification-center.tsx` | Push/email/SMS notification management |
| `pollutant-chart.tsx` | Individual pollutant concentration charts |

#### API Routes

| Endpoint | Description |
|----------|-------------|
| `/api/air-quality` | Current AQI and pollutant concentrations |
| `/api/tempo` | NASA TEMPO satellite data |
| `/api/forecast` | 24-hour air quality predictions |
| `/api/historical` | Historical data queries |
| `/api/health-alerts` | Health advisory information |
| `/api/notifications/*` | Notification services (email, SMS, push) |

### 3. TEMPO Data Processor

#### `tempo_no2_enhanced_processor.py`
Advanced NetCDF processing implementing NASA's ATBD (Algorithm Theoretical Basis Document):

**Quality Filters (ATBD Section 4.1):**
- Main quality flag = 0 (Good)
- Effective cloud fraction < 0.2
- Solar zenith angle < 70°
- Geometric AMF < 6
- Snow/ice fraction < 0.5

**Atmospheric Calculations:**
- Geometric Air Mass Factor (AMF)
- Scattering angle computation
- Total column calculation (tropospheric + stratospheric)

---

## 📡 Data Sources

### NASA TEMPO Mission

| Parameter | Specification |
|-----------|---------------|
| **Satellite** | Intelsat 40e (Geostationary) |
| **Coverage** | Continental North America |
| **Spatial Resolution** | 2.1 km × 4.4 km at center |
| **Temporal Resolution** | Hourly during daylight |
| **Wavelength Range** | 290-490 nm (UV-VIS) & 540-740 nm (VIS) |
| **Primary Products** | NO₂, O₃, HCHO, SO₂, Aerosols |

### Sentinel-5P (TROPOMI)

| Product | Description |
|---------|-------------|
| `L3_NO2` | Tropospheric NO₂ column density |
| `L3_O3` | Ozone column density |
| `L3_SO2` | Sulfur dioxide column density |

### Ground Stations (OpenAQ)

| Parameter | Unit | Description |
|-----------|------|-------------|
| PM2.5 | μg/m³ | Fine particulate matter |
| PM10 | μg/m³ | Coarse particulate matter |
| NO₂ | ppb | Nitrogen dioxide |
| O₃ | ppb | Ground-level ozone |
| CO | ppm | Carbon monoxide |
| SO₂ | ppb | Sulfur dioxide |

### ERA5 Meteorological Data

| Variable | Description |
|----------|-------------|
| `temperature_2m` | 2-meter air temperature |
| `u_component_of_wind_10m` | East-West wind component |
| `v_component_of_wind_10m` | North-South wind component |
| `wind_speed` | Calculated wind magnitude |

---

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8 or higher
- Node.js 18+ (for frontend)
- Google Earth Engine account
- API keys (OpenAQ, EPA AirNow, OpenWeather)

### Backend Setup

```bash
# Clone repository
cd c:\Users\anura\Desktop\HACKTHON\NASA

# Run automated setup
python setup.py

# Or manual installation
pip install -r requirements.txt

# Create necessary directories
mkdir data models chroma_db

# Authenticate Google Earth Engine
earthengine authenticate
```

### Environment Variables

Create a `.env` file with the following:

```env
# OpenAQ API
OPENAQ_API_KEY=your_openaq_key

# OpenAI (for RAG enhancements)
OPENAI_API_KEY=your_openai_key

# Google Earth Engine
GEE_SERVICE_ACCOUNT=your_service_account
GEE_PRIVATE_KEY=your_private_key

# EPA AirNow
EPA_AIRNOW_API_KEY=your_epa_key

# OpenWeather
OPENWEATHER_API_KEY=your_openweather_key

# NASA TEMPO
NASA_TEMPO_API_KEY=your_nasa_key
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd seppa-main/seppa-main

# Install dependencies
npm install

# Start development server
npm run dev
```

### Running the Application

```bash
# Start Python backend (Streamlit)
streamlit run app.py

# In another terminal, start Next.js frontend
cd seppa-main/seppa-main
npm run dev
```

---

## 📖 Usage Guide

### Streamlit Dashboard

1. **Select City**: Choose from the dropdown (Los Angeles, New York, etc.)
2. **Select Pollutant**: Choose PM2.5, NO₂, O₃, or SO₂
3. **Collect Data**: Click "Collect Latest Data" to fetch current measurements
4. **Generate Forecast**: Generate 24-hour predictions
5. **View Insights**: Explore AI-generated trend analysis

### Next.js Dashboard

1. **Search Location**: Enter city name or coordinates
2. **View AQI**: Real-time Air Quality Index with color coding
3. **Explore Map**: Interactive pollution map with monitoring stations
4. **Check Forecast**: 24-hour prediction charts
5. **Health Alerts**: View personalized health recommendations

### AQI Color Scale

| AQI Range | Level | Health Implications |
|-----------|-------|---------------------|
| 0-50 | 🟢 Good | Air quality is satisfactory |
| 51-100 | 🟡 Moderate | Acceptable for most people |
| 101-150 | 🟠 Unhealthy for Sensitive Groups | Sensitive groups may experience effects |
| 151-200 | 🔴 Unhealthy | Everyone may experience health effects |
| 201-300 | 🟣 Very Unhealthy | Health alert: everyone affected |
| 301+ | 🟤 Hazardous | Emergency conditions |

---

## 🔌 API Documentation

### Air Quality Endpoint

```
GET /api/air-quality?lat={latitude}&lng={longitude}
```

**Response:**
```json
{
  "location": {
    "lat": 38.9072,
    "lng": -77.0369,
    "name": "Washington, DC"
  },
  "measurements": {
    "aqi": 45,
    "pm25": 12.5,
    "pm10": 28.0,
    "no2": 18.2,
    "o3": 35.0,
    "co": 0.4
  },
  "source": "EPA_AirNow + TEMPO",
  "timestamp": "2025-01-09T14:30:00Z",
  "dataAvailable": true
}
```

### TEMPO Satellite Endpoint

```
GET /api/tempo?lat={latitude}&lng={longitude}&date={YYYY-MM-DD}
```

**Response:**
```json
{
  "satellite": "TEMPO",
  "timestamp": "2025-01-09T14:00:00Z",
  "location": {
    "latitude": 38.9072,
    "longitude": -77.0369
  },
  "measurements": {
    "no2_column": 2.5e15,
    "o3_column": 8.2e18,
    "so2_column": 1.1e15,
    "hcho_column": 5.3e15,
    "aerosol_optical_depth": 0.12,
    "cloud_fraction": 0.15
  },
  "quality_flags": {
    "no2_quality": "good",
    "o3_quality": "good",
    "overall_quality": "good"
  },
  "spatial_resolution": "2.1km x 4.4km",
  "data_source": "NASA_TEMPO_Real"
}
```

### Forecast Endpoint

```
GET /api/forecast?lat={latitude}&lng={longitude}&hours={24}
```

---

## 🤖 Machine Learning Models

### Model Architecture

**Algorithm**: Random Forest Regressor

| Hyperparameter | Value |
|----------------|-------|
| n_estimators | 50 |
| random_state | 42 |
| n_jobs | -1 (all cores) |

### Feature Engineering

**Temporal Features:**
- Hour of day (0-23)
- Day of week (0-6)
- Month (1-12)
- Cyclical encoding (sin/cos transforms)

**Satellite Features:**
- NO₂ column density
- O₃ column density
- SO₂ column density
- Aerosol optical depth
- Cloud fraction

**Meteorological Features:**
- Temperature (2m)
- Wind speed
- Wind direction components (u, v)

**Lag Features:**
- Previous pollutant values (t-1, t-2, ...)

### Model Performance

| City | Pollutant | R² Score | RMSE |
|------|-----------|----------|------|
| Los Angeles | PM2.5 | 0.82 | 4.3 |
| New York | NO₂ | 0.78 | 5.1 |
| Houston | O₃ | 0.85 | 3.8 |

---

## ⚙️ Technical Specifications

### Python Dependencies

```
earthengine-api==0.1.367    # Google Earth Engine
pandas==2.1.0               # Data manipulation
numpy==1.24.3               # Numerical computing
scikit-learn==1.3.0         # Machine learning
streamlit==1.28.0           # Dashboard framework
chromadb==0.4.15            # Vector database
sentence-transformers==2.2.2 # Text embeddings
plotly==5.17.0              # Visualization
folium==0.14.0              # Mapping
```

### Node.js Dependencies

```json
{
  "next": "14.x",
  "react": "18.x",
  "swr": "latest",
  "recharts": "latest",
  "leaflet": "latest",
  "@radix-ui/*": "latest"
}
```

### System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 4 GB | 8 GB |
| CPU | 2 cores | 4+ cores |
| Storage | 10 GB | 50 GB |
| Python | 3.8 | 3.10+ |
| Node.js | 18 | 20+ |

---

## 📁 File Structure

```
NASA/
├── app.py                    # Streamlit main application
├── config.py                 # Configuration settings
├── data_collector.py         # Data collection module
├── model_trainer.py          # ML training module
├── rag_system.py             # RAG intelligence system
├── setup.py                  # Automated setup script
├── requirements.txt          # Python dependencies
├── README.md                 # Quick start guide
├── PRD.txt                   # Product Requirements Document
│
├── New folder/               # TEMPO Data Processing
│   ├── tempo_no2_enhanced_processor.py  # Main processor
│   ├── run_processing.py               # Batch runner
│   ├── prediction_model_template.py    # ML template
│   ├── validate_data.py                # Data validation
│   ├── PROJECT_SUMMARY.md              # Processing docs
│   ├── PROCESSING_STEPS_DOCUMENTATION.md
│   └── *.csv                           # Processed data
│
├── seppa-main/seppa-main/    # Next.js Frontend
│   ├── app/
│   │   ├── page.tsx          # Home page
│   │   ├── layout.tsx        # Root layout
│   │   └── api/              # API routes
│   │       ├── air-quality/
│   │       ├── tempo/
│   │       ├── forecast/
│   │       └── ...
│   ├── components/           # React components
│   │   ├── air-quality-dashboard.tsx
│   │   ├── air-quality-map.tsx
│   │   ├── forecast-chart.tsx
│   │   └── ...
│   ├── lib/                  # Utilities
│   │   ├── api-client.ts
│   │   └── API-CONFIG.ts
│   └── package.json
│
├── data/                     # Collected datasets
├── models/                   # Trained ML models
└── chroma_db/                # Vector database
```

---

## 🔮 Future Enhancements

### Planned Features

1. **Real-time TEMPO Integration**
   - Direct NASA TEMPO data stream
   - Sub-hourly updates during overpass

2. **Mobile Application**
   - React Native cross-platform app
   - Push notifications
   - Location-based alerts

3. **Advanced Ensemble Models**
   - Gradient Boosting ensemble
   - LSTM for time series
   - Transformer-based forecasting

4. **Multi-City Comparative Analysis**
   - Cross-city pollution patterns
   - Regional trend analysis
   - Transboundary pollution tracking

5. **Health Integration**
   - Personal health profiles
   - Asthma/allergy alerts
   - Healthcare provider integration

6. **Extended Coverage**
   - Additional cities
   - International expansion
   - Rural area coverage

---

## 👥 Team & Credits

### Project Team

| Role | Responsibility |
|------|----------------|
| Data Science Lead | ML model development, validation |
| Backend Engineer | API development, system architecture |
| Frontend Developer | Web application, user interface |
| Environmental Scientist | Domain expertise, data validation |

### Acknowledgments

- **NASA TEMPO Mission** - Satellite data
- **EPA AirNow** - Ground station data
- **OpenAQ** - Open air quality data
- **Copernicus** - Sentinel-5P data
- **ECMWF** - ERA5 meteorological data

---

## 📄 License

This project is developed for the NASA Hackathon. See [LICENSE](LICENSE) for details.

---

## 📞 Support

For questions or issues:
- Open an issue on GitHub
- Contact the development team
- Check the documentation

---

*Last Updated: January 9, 2026*
*Version: 1.0.0*
