# TEMPO NO2 L3 Data Processing - Complete Documentation

## Based on TEMPO NO2 ATBD v1.0 (DOI: 10.5067/WX026254FI2U)

---

## PROCESSING PIPELINE OVERVIEW

### Step 1: Data Ingestion
**Location:** `read_nc_file()` method

**Variables Extracted:**

#### Geolocation Group (ATBD Section 3.3):
- `latitude` - Pixel center latitude (degrees)
- `longitude` - Pixel center longitude (degrees)
- `time` - Observation time (seconds since 1980-01-06T00:00:00Z)
- `solar_zenith_angle` - SZA (degrees)
- `viewing_zenith_angle` - VZA (degrees)
- `relative_azimuth_angle` - RAA (degrees)

#### Product Group (ATBD Table 9):
- `vertical_column_troposphere` - Tropospheric NO2 VCD (molecules/cm²)
- `vertical_column_stratosphere` - Stratospheric NO2 VCD (molecules/cm²)
- `vertical_column_troposphere_uncertainty` - Uncertainty (molecules/cm²)
- `main_data_quality_flag` - Quality flag (0=good, 1=suspect, 2=bad)

#### Support Data Group:
- `eff_cloud_fraction` - Effective cloud fraction (0-1)
- `amf_troposphere` - Tropospheric air mass factor
- `amf_stratosphere` - Stratospheric air mass factor
- `surface_pressure` - Surface pressure (hPa)
- `tropopause_pressure` - Tropopause pressure (hPa)
- `terrain_height` - Terrain height (m)
- `albedo` - Surface albedo (440 nm)
- `fitted_slant_column` - Fitted slant column (molecules/cm²)
- `snow_ice_fraction` - Snow/ice fraction (0-1)

---

## Step 2: Quality Filtering (ATBD Section 4.1)

### Filter 1: Main Quality Flag
```
KEEP IF: main_data_quality_flag == 0
```
**Reason:** Only use pixels marked as "good quality" by L2 processor

### Filter 2: Cloud Fraction
```
KEEP IF: eff_cloud_fraction < 0.2
```
**Reason:** Clouds interfere with NO2 retrieval (ATBD Section 4.1)

### Filter 3: Solar Zenith Angle
```
KEEP IF: solar_zenith_angle < 70°
```
**Reason:** High SZA reduces signal quality (ATBD Section 3.1.5)

### Filter 4: Geometric Air Mass Factor
```
AMF_geo = sec(SZA) + sec(VZA)
AMF_geo = 1/cos(SZA) + 1/cos(VZA)

KEEP IF: AMF_geo < 6
```
**Reason:** Extreme viewing geometries increase retrieval errors (ATBD Section 3.1.3.1)

### Filter 5: Valid Data
```
KEEP IF: 
  - NOT NaN
  - vertical_column_troposphere >= 0
```
**Reason:** Remove invalid/missing data

### Filter 6: Snow/Ice Coverage
```
KEEP IF: snow_ice_fraction < 0.5
```
**Reason:** Snow/ice affects surface albedo and retrieval accuracy (ATBD Section 4.1)

---

## Step 3: Atmospheric Calculations

### 3.1 Total Column Calculation (ATBD Section 4.2)
```
VCD_total = VCD_troposphere + VCD_stratosphere
```

**IMPORTANT:** Do NOT use `support_data/vertical_column_total` directly.
Always calculate from tropospheric + stratospheric components.

### 3.2 Geometric Air Mass Factor (ATBD Section 3.1.3.1)
```
AMF_geo = sec(θ_sun) + sec(θ_view)
        = 1/cos(SZA) + 1/cos(VZA)
```

**Physical Meaning:** Path length enhancement factor for light traveling through atmosphere

### 3.3 Scattering Angle Calculation (ATBD Section 3.1.3)
```
cos(Θ) = -cos(SZA) × cos(VZA) + sin(SZA) × sin(VZA) × cos(RAA)

Θ = arccos(cos(Θ))
```

**Physical Meaning:** Angle between incident sunlight and scattered light to sensor
**Use:** Characterizes scattering geometry affecting retrieval

---

## Step 4: Time Conversion

### TEMPO Time Reference
```
Reference: 1980-01-06T00:00:00Z
Time units: seconds since reference

datetime = reference + timedelta(seconds=time_value)
```

**Example:**
- time = 1426377600 seconds
- datetime = 2025-03-15T12:00:00Z

---

## Step 5: Feature Engineering for Predictions

### 5.1 Temporal Features
```python
year, month, day, hour, minute
day_of_year (1-365/366)
day_of_week (0=Monday, 6=Sunday)
is_weekend (0 or 1)
```

### 5.2 Cyclic Temporal Encoding
```python
hour_sin = sin(2π × hour / 24)
hour_cos = cos(2π × hour / 24)
month_sin = sin(2π × month / 12)
month_cos = cos(2π × month / 12)
```

**Reason:** Captures cyclical nature of time (hour 23 is close to hour 0)

### 5.3 Spatial Gridding
```python
lat_grid = round(latitude / resolution) × resolution
lon_grid = round(longitude / resolution) × resolution
```

**Default resolution:** 0.05° (~5.5 km at equator)

---

## Step 6: Location-Based Time Series

### Aggregation by Grid Cell
For each unique (lat_grid, lon_grid):

**Statistics Calculated:**
- `n_observations` - Number of valid observations
- `first_observation` - Earliest datetime
- `last_observation` - Latest datetime
- `mean_no2_trop` - Mean tropospheric NO2
- `std_no2_trop` - Standard deviation
- `min_no2_trop` - Minimum value
- `max_no2_trop` - Maximum value
- `mean_terrain_height` - Average terrain height
- `mean_surface_pressure` - Average surface pressure
- `mean_cloud_fraction` - Average cloud fraction

**Use for Predictions:**
- Historical baseline for each location
- Temporal variability assessment
- Location-specific characteristics

---

## Step 7: Output Archives

### Archive 1: Full Point-Level Data
**File:** `tempo_no2_full_archive_enhanced.csv`

**Contents:**
- Every valid measurement (after quality filtering)
- All geolocation data
- All atmospheric parameters
- All temporal features
- Prediction-ready format

**Use:** Training machine learning models, detailed analysis

### Archive 2: Location Time-Series
**File:** `tempo_no2_location_timeseries.csv`

**Contents:**
- One row per unique location
- Aggregated statistics
- Temporal coverage info
- Location characteristics

**Use:** Spatial analysis, location-based predictions

---

## MATHEMATICAL FORMULAS SUMMARY

### 1. Geometric AMF (ATBD Eq. 3.1.3.1)
```
AMF_geo = 1/cos(θ_sun) + 1/cos(θ_view)
```

### 2. Scattering Angle (ATBD Eq. 3.1.3)
```
cos(Θ_scatter) = -cos(θ_sun)cos(θ_view) + sin(θ_sun)sin(θ_view)cos(φ_rel)
```

### 3. Total Column (ATBD Section 4.2)
```
VCD_total = VCD_trop + VCD_strat
```

### 4. Slant Column to Vertical Column (ATBD Eq. 3.1.1)
```
VCD = SCD / AMF
```

### 5. Tropospheric AMF (ATBD Eq. 3.1.3)
```
AMF_trop = Σ(w_i × m_i)
where:
  w_i = scattering weight at layer i
  m_i = box air mass factor at layer i
```

---

## DATA QUALITY METRICS

### Pixel-Level Quality
- **Excellent:** QA=0, CF<0.1, SZA<60°, AMF_geo<4
- **Good:** QA=0, CF<0.2, SZA<70°, AMF_geo<6
- **Marginal:** QA=1 or higher CF/SZA/AMF

### Uncertainty Sources (ATBD Table 11)
1. **Spectral fitting:** ~0.5-1.0 × 10¹⁵ molecules/cm²
2. **AMF calculation:** 10-30% of VCD
3. **Stratospheric correction:** ~0.3 × 10¹⁵ molecules/cm²
4. **Cloud effects:** Variable, reduced by filtering

---

## PREDICTION MODEL FEATURES

### Input Features for ML Models:

**Temporal:**
- hour, day_of_year, month, is_weekend
- hour_sin, hour_cos, month_sin, month_cos

**Spatial:**
- latitude, longitude
- terrain_height_m

**Atmospheric:**
- surface_pressure_hPa
- tropopause_pressure_hPa
- surface_albedo

**Observational:**
- solar_zenith_angle
- viewing_zenith_angle
- amf_geometric
- scatter_angle

**Historical (from location time-series):**
- mean_no2_trop (baseline)
- std_no2_trop (variability)

**Target Variable:**
- no2_troposphere (molecules/cm²)

---

## VALIDATION CHECKS

### Before Using Data:
1. ✓ Check date range coverage
2. ✓ Verify spatial extent
3. ✓ Confirm no NaN values in key columns
4. ✓ Check NO2 values are physically reasonable (0 to ~1×10¹⁷)
5. ✓ Verify temporal features are correct
6. ✓ Confirm grid resolution matches requirements

### Data Quality Indicators:
```python
# Check percentage of data retained after filtering
retention_rate = (n_valid / n_total) × 100

# Typical retention: 20-40% (depends on cloud cover, viewing geometry)
```

---

## REFERENCES

1. TEMPO NO2 ATBD v1.0 (DOI: 10.5067/WX026254FI2U)
2. TEMPO Data User's Guide
3. OMI NO2 Algorithm (heritage algorithm)
4. TROPOMI NO2 ATBD (similar methodology)

---

## PROCESSING WORKFLOW DIAGRAM

```
Raw NetCDF Files (70+ files)
         ↓
    Read Data
         ↓
  Quality Filtering (6 filters)
         ↓
  Calculate Derived Variables
  - Total column
  - Geometric AMF
  - Scattering angle
         ↓
  Extract Temporal Features
  - Date/time components
  - Cyclic encoding
         ↓
  Create Point-Level Archive
  (All valid measurements)
         ↓
  Spatial Gridding (0.05°)
         ↓
  Location Time-Series
  (Aggregated statistics)
         ↓
  Save CSV Archives
  - Full data
  - Location summaries
```

---

## NEXT STEPS FOR PREDICTION

1. **Load Archives:**
   ```python
   df_full = pd.read_csv('tempo_no2_full_archive_enhanced.csv')
   df_locations = pd.read_csv('tempo_no2_location_timeseries.csv')
   ```

2. **Merge Historical Baselines:**
   ```python
   df_merged = df_full.merge(
       df_locations[['latitude', 'longitude', 'mean_no2_trop', 'std_no2_trop']],
       on=['latitude', 'longitude']
   )
   ```

3. **Train Prediction Model:**
   - Use temporal + spatial + atmospheric features
   - Target: no2_troposphere
   - Consider: Random Forest, XGBoost, or Neural Network

4. **Validate:**
   - Time-based split (train on earlier dates, test on later)
   - Spatial cross-validation
   - Compare predictions to held-out observations

---

**END OF DOCUMENTATION**
