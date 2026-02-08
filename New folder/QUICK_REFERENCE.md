# TEMPO NO2 Processing - Quick Reference Card

## 🚀 Quick Start (3 Commands)

```bash
# 1. Process all data (5-15 min)
python run_processing.py

# 2. Validate quality (30 sec)
python validate_data.py

# 3. Train model (2-5 min)
python prediction_model_template.py
```

---

## 📁 Files You Need

### Input
- `TEMPO_NO2_L3_NRT_V02-20250922_174919/` (70+ .nc files)
- `TEMPO_NO2_L3_V04-20250922_174759/` (70+ .nc files)

### Output
- `tempo_no2_full_archive_enhanced.csv` (all measurements)
- `tempo_no2_location_timeseries.csv` (location summaries)

---

## 🔬 Processing Steps

```
NetCDF Files (70+)
    ↓
Quality Filtering (6 filters)
    ↓
Atmospheric Corrections
    ↓
Feature Engineering
    ↓
CSV Archives
    ↓
ML Model Training
    ↓
Predictions
```

---

## 📊 Quality Filters (ATBD 4.1)

1. ✅ Quality flag = 0
2. ✅ Cloud fraction < 0.2
3. ✅ Solar zenith angle < 70°
4. ✅ Geometric AMF < 6
5. ✅ No NaN/negative values
6. ✅ Snow/ice fraction < 0.5

**Typical retention:** 20-40% of pixels

---

## 🧮 Key Calculations

### Geometric AMF (ATBD 3.1.3.1)
```
AMF_geo = 1/cos(SZA) + 1/cos(VZA)
```

### Total Column (ATBD 4.2)
```
VCD_total = VCD_trop + VCD_strat
```

### Scattering Angle (ATBD 3.1.3)
```
cos(Θ) = -cos(SZA)×cos(VZA) + sin(SZA)×sin(VZA)×cos(RAA)
```

---

## 🤖 ML Model Features (25 total)

### Temporal (9)
- hour, day_of_year, month, day_of_week, is_weekend
- hour_sin, hour_cos, month_sin, month_cos

### Spatial (2)
- latitude, longitude

### Atmospheric (10)
- solar_zenith_angle, viewing_zenith_angle
- amf_geometric, scatter_angle
- surface_pressure, tropopause_pressure
- terrain_height, surface_albedo, cloud_fraction

### Historical (4)
- mean_no2_trop, std_no2_trop
- mean_terrain_height, mean_surface_pressure

---

## 📈 Expected Performance

- **R² Score:** 0.70-0.85
- **RMSE:** 1-3 × 10¹⁵ molecules/cm²
- **MAE:** 0.5-2 × 10¹⁵ molecules/cm²

---

## 💻 Code Snippets

### Load Processed Data
```python
import pandas as pd

df = pd.read_csv('tempo_no2_full_archive_enhanced.csv', 
                 parse_dates=['datetime'])
```

### Filter by Location
```python
# Get data for specific location (±0.05°)
location_data = df[
    (df['latitude'].between(39.95, 40.05)) &
    (df['longitude'].between(-75.05, -74.95))
]
```

### Make Prediction
```python
from prediction_model_template import NO2PredictionModel
from datetime import datetime

predictor = NO2PredictionModel()
# ... load and train model ...

prediction = predictor.predict_future(
    future_datetime=datetime(2025, 10, 1, 14, 0, 0),
    latitude=40.0,
    longitude=-75.0,
    atmospheric_conditions={...}
)
```

### Plot Time Series
```python
import matplotlib.pyplot as plt

plt.plot(location_data['datetime'], 
         location_data['no2_troposphere'])
plt.xlabel('Date')
plt.ylabel('NO2 (molecules/cm²)')
plt.show()
```

### Create Map
```python
df_loc = pd.read_csv('tempo_no2_location_timeseries.csv')

plt.scatter(df_loc['longitude'], df_loc['latitude'],
           c=df_loc['mean_no2_trop'], cmap='YlOrRd')
plt.colorbar(label='Mean NO2')
plt.show()
```

---

## 🔧 Common Customizations

### Change Grid Resolution
```python
# In run_processing.py
df_locations = processor.create_location_timeseries(
    df_full, 
    resolution=0.1  # Change from 0.05 to 0.1
)
```

### Adjust Cloud Filter
```python
# In tempo_no2_enhanced_processor.py
self.CLOUD_FRACTION_THRESHOLD = 0.3  # More lenient
```

### Use Different Model
```python
# In prediction_model_template.py
predictor.train_model(X, y, model_type='gradient_boosting')
```

---

## ⚠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| No files found | Check folder paths |
| Permission denied | Close programs using files |
| Low retention (<10%) | Check data quality, cloud cover |
| Poor model (R²<0.5) | Need more data or features |
| Missing values | Run validation script |

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | User guide |
| `PROCESSING_STEPS_DOCUMENTATION.md` | Technical details |
| `PROJECT_SUMMARY.md` | Overview |
| `QUICK_REFERENCE.md` | This file |

---

## ✅ Validation Checklist

Before predictions:
- [ ] Processed all NetCDF files
- [ ] Created both CSV archives
- [ ] Ran validation script (all passed)
- [ ] Checked date range (>7 days recommended)
- [ ] Verified spatial coverage
- [ ] Trained model (R² > 0.6)
- [ ] Tested predictions

---

## 📊 Data Columns Reference

### Full Archive (35+ columns)

**Essential:**
- datetime, latitude, longitude
- no2_troposphere, no2_stratosphere, no2_total
- cloud_fraction, solar_zenith_angle

**Atmospheric:**
- surface_pressure_hPa, terrain_height_m
- amf_geometric, scatter_angle

**Temporal:**
- hour, month, day_of_year
- hour_sin, hour_cos, month_sin, month_cos

**Historical:**
- mean_no2_trop, std_no2_trop

### Location Archive (12 columns)

- latitude, longitude
- n_observations
- mean_no2_trop, std_no2_trop
- min_no2_trop, max_no2_trop
- first_observation, last_observation

---

## 🎯 Typical NO2 Values

| Level | Value (molecules/cm²) | Description |
|-------|----------------------|-------------|
| Clean | < 5 × 10¹⁵ | Rural/remote |
| Moderate | 5-15 × 10¹⁵ | Suburban |
| Elevated | 15-30 × 10¹⁵ | Urban |
| High | > 30 × 10¹⁵ | Polluted urban |

---

## 🕐 Processing Times

| Task | Time | CPU |
|------|------|-----|
| Process 70 files | 5-15 min | High |
| Create DataFrame | 1-2 min | Medium |
| Validate data | 30 sec | Low |
| Train model | 2-5 min | High |
| Make prediction | <1 sec | Low |

---

## 📞 Quick Help

**Data issues?**
```bash
python validate_data.py
```

**Check file structure?**
```python
import pandas as pd
df = pd.read_csv('tempo_no2_full_archive_enhanced.csv')
print(df.info())
print(df.describe())
```

**Model not working?**
- Check R² score (should be >0.6)
- Verify feature columns exist
- Ensure no NaN values
- Try more training data

---

## 🔗 Resources

- **TEMPO NO2 ATBD:** DOI: 10.5067/WX026254FI2U
- **NASA TEMPO:** https://tempo.si.edu/
- **Earthdata:** https://earthdata.nasa.gov/

---

**Print this card for quick reference!**
