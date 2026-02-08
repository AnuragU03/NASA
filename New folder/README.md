# TEMPO NO2 Data Processing & Prediction System

Complete pipeline for processing TEMPO NO2 Level 3 satellite data and building prediction models.

## 📁 Files Overview

### Core Processing
- **`tempo_no2_enhanced_processor.py`** - Main data processor with all ATBD calculations
- **`run_processing.py`** - Quick-start script to process all data
- **`prediction_model_template.py`** - Machine learning model for NO2 predictions

### Documentation
- **`PROCESSING_STEPS_DOCUMENTATION.md`** - Detailed explanation of every calculation
- **`README.md`** - This file

## 🚀 Quick Start

### Step 1: Process Raw Data

```bash
python run_processing.py
```

This will:
1. Read all 70+ NetCDF files from both folders
2. Apply quality filtering (ATBD Section 4.1)
3. Calculate atmospheric corrections
4. Extract temporal features
5. Create two CSV archives:
   - `tempo_no2_full_archive_enhanced.csv` - All measurements
   - `tempo_no2_location_timeseries.csv` - Location summaries

**Expected runtime:** 5-15 minutes (depends on data size)

### Step 2: Train Prediction Model

```bash
python prediction_model_template.py
```

This will:
1. Load processed archives
2. Prepare features for machine learning
3. Train Random Forest model
4. Evaluate performance
5. Show feature importance
6. Demonstrate future predictions

## 📊 Output Files

### 1. Full Archive (`tempo_no2_full_archive_enhanced.csv`)

**Contains:** Every valid measurement after quality filtering

**Key Columns:**
- `datetime` - Observation time
- `latitude`, `longitude` - Location
- `no2_troposphere` - Tropospheric NO2 (molecules/cm²)
- `no2_stratosphere` - Stratospheric NO2
- `no2_total` - Total column
- `cloud_fraction` - Cloud coverage
- `solar_zenith_angle` - Sun angle
- `terrain_height_m` - Elevation
- `hour_sin`, `hour_cos` - Cyclic time encoding
- `mean_no2_trop` - Historical baseline for location
- ... and 30+ more features

**Size:** ~50-200 MB (depends on data volume)

**Use for:** Training ML models, detailed analysis

### 2. Location Time-Series (`tempo_no2_location_timeseries.csv`)

**Contains:** One row per unique location (0.05° grid)

**Key Columns:**
- `latitude`, `longitude` - Grid cell center
- `n_observations` - Number of measurements
- `mean_no2_trop` - Average NO2 level
- `std_no2_trop` - Variability
- `first_observation`, `last_observation` - Temporal coverage
- `mean_terrain_height` - Location characteristics

**Size:** ~1-10 MB

**Use for:** Spatial analysis, location baselines

## 🔬 Processing Details

### Quality Filters Applied (ATBD Section 4.1)

1. ✅ Main quality flag = 0 (good quality)
2. ✅ Cloud fraction < 0.2 (20%)
3. ✅ Solar zenith angle < 70°
4. ✅ Geometric AMF < 6
5. ✅ No NaN or negative values
6. ✅ Snow/ice fraction < 0.5

**Typical retention rate:** 20-40% of pixels pass all filters

### Calculations Performed

#### Geometric Air Mass Factor (ATBD 3.1.3.1)
```
AMF_geo = 1/cos(SZA) + 1/cos(VZA)
```

#### Scattering Angle (ATBD 3.1.3)
```
cos(Θ) = -cos(SZA)×cos(VZA) + sin(SZA)×sin(VZA)×cos(RAA)
```

#### Total Column (ATBD 4.2)
```
VCD_total = VCD_troposphere + VCD_stratosphere
```

#### Temporal Features
- Hour, day, month, year
- Day of year (1-365)
- Day of week (0-6)
- Cyclic encoding (sin/cos)

## 🤖 Prediction Model

### Features Used

**Temporal (9 features):**
- hour, day_of_year, month, day_of_week, is_weekend
- hour_sin, hour_cos, month_sin, month_cos

**Spatial (2 features):**
- latitude, longitude

**Atmospheric (10 features):**
- solar_zenith_angle, viewing_zenith_angle
- amf_geometric, scatter_angle
- surface_pressure, tropopause_pressure
- terrain_height, surface_albedo
- cloud_fraction

**Historical (4 features):**
- mean_no2_trop (location baseline)
- std_no2_trop (location variability)
- mean_terrain_height
- mean_surface_pressure

**Total: 25 features**

### Model Performance (Typical)

- **R² Score:** 0.70-0.85
- **RMSE:** 1-3 × 10¹⁵ molecules/cm²
- **MAE:** 0.5-2 × 10¹⁵ molecules/cm²

### Making Predictions

```python
from prediction_model_template import NO2PredictionModel
from datetime import datetime

# Load trained model
predictor = NO2PredictionModel()
predictor.load_data('tempo_no2_full_archive_enhanced.csv',
                    'tempo_no2_location_timeseries.csv')
X, y = predictor.prepare_features(df)
predictor.train_model(X, y)

# Predict for future time/location
future_time = datetime(2025, 10, 1, 14, 0, 0)
lat, lon = 40.0, -75.0

conditions = {
    'solar_zenith_angle': 30.0,
    'viewing_zenith_angle': 20.0,
    'surface_pressure_hPa': 1013.0,
    'cloud_fraction': 0.1,
    # ... other atmospheric parameters
}

predicted_no2 = predictor.predict_future(future_time, lat, lon, conditions)
print(f"Predicted NO2: {predicted_no2:.2e} molecules/cm²")
```

## 📈 Data Validation

### Check Data Quality

```python
import pandas as pd

df = pd.read_csv('tempo_no2_full_archive_enhanced.csv', parse_dates=['datetime'])

# Basic checks
print(f"Total records: {len(df):,}")
print(f"Date range: {df['datetime'].min()} to {df['datetime'].max()}")
print(f"Spatial extent: Lat {df['latitude'].min():.1f} to {df['latitude'].max():.1f}")
print(f"                Lon {df['longitude'].min():.1f} to {df['longitude'].max():.1f}")

# NO2 statistics
print(f"\nNO2 Troposphere (molecules/cm²):")
print(df['no2_troposphere'].describe())

# Check for missing values
print(f"\nMissing values:")
print(df.isnull().sum()[df.isnull().sum() > 0])
```

## 🗺️ Spatial Analysis

### Create Maps

```python
import matplotlib.pyplot as plt

# Load location data
df_loc = pd.read_csv('tempo_no2_location_timeseries.csv')

# Plot mean NO2 by location
plt.figure(figsize=(12, 8))
plt.scatter(df_loc['longitude'], df_loc['latitude'], 
           c=df_loc['mean_no2_trop'], cmap='YlOrRd', s=50)
plt.colorbar(label='Mean NO2 (molecules/cm²)')
plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.title('Mean Tropospheric NO2 by Location')
plt.show()
```

## ⏱️ Temporal Analysis

### Time Series for Specific Location

```python
# Load full data
df = pd.read_csv('tempo_no2_full_archive_enhanced.csv', parse_dates=['datetime'])

# Select location (example: 40°N, 75°W)
location_data = df[
    (df['latitude'].between(39.95, 40.05)) &
    (df['longitude'].between(-75.05, -74.95))
].sort_values('datetime')

# Plot time series
plt.figure(figsize=(14, 6))
plt.plot(location_data['datetime'], location_data['no2_troposphere'])
plt.xlabel('Date')
plt.ylabel('NO2 Troposphere (molecules/cm²)')
plt.title('NO2 Time Series at (40°N, 75°W)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

## 🔧 Customization

### Adjust Grid Resolution

```python
# In run_processing.py, change:
df_locations = processor.create_location_timeseries(df_full, resolution=0.1)  # 0.1° instead of 0.05°
```

### Modify Quality Filters

```python
# In tempo_no2_enhanced_processor.py, adjust thresholds:
self.CLOUD_FRACTION_THRESHOLD = 0.3  # More lenient (default: 0.2)
self.SZA_THRESHOLD = 75  # More lenient (default: 70)
```

### Change Model Type

```python
# In prediction_model_template.py:
predictor.train_model(X, y, model_type='gradient_boosting')  # Instead of 'random_forest'
```

## 📚 References

1. **TEMPO NO2 ATBD v1.0**  
   DOI: 10.5067/WX026254FI2U

2. **TEMPO Data User's Guide**  
   https://tempo.si.edu/data.html

3. **NASA Earthdata**  
   https://earthdata.nasa.gov/

## ❓ Troubleshooting

### Issue: "No files found"
**Solution:** Check folder paths in `run_processing.py`

### Issue: "Permission denied" reading NetCDF
**Solution:** Close any programs that might have files open

### Issue: "Low data retention (<10%)"
**Solution:** Data may have poor quality. Check cloud cover and viewing geometry.

### Issue: "Model performance poor (R² < 0.5)"
**Solution:** 
- Need more training data
- Check for missing features
- Try different model hyperparameters

## 📧 Support

For questions about:
- **TEMPO data:** NASA Earthdata support
- **Processing code:** Check PROCESSING_STEPS_DOCUMENTATION.md
- **ATBD calculations:** Refer to TEMPO NO2 ATBD document

## ✅ Checklist

Before running predictions:
- [ ] Processed all NetCDF files
- [ ] Created both CSV archives
- [ ] Verified data quality (no excessive NaNs)
- [ ] Checked spatial/temporal coverage
- [ ] Trained model with R² > 0.6
- [ ] Validated predictions on test set

---

**Version:** 1.0  
**Last Updated:** 2025  
**Based on:** TEMPO NO2 ATBD v1.0
