"""
Data Validation Script
Checks processed archives for quality and completeness
"""

import pandas as pd
import numpy as np
from pathlib import Path

def validate_archives():
    """Comprehensive validation of processed data"""
    
    print("="*70)
    print("TEMPO NO2 DATA VALIDATION")
    print("="*70)
    
    # Check if files exist
    full_archive = 'tempo_no2_full_archive_enhanced.csv'
    location_archive = 'tempo_no2_location_timeseries.csv'
    
    if not Path(full_archive).exists():
        print(f"\n❌ ERROR: {full_archive} not found!")
        print("   Run 'python run_processing.py' first.")
        return False
    
    if not Path(location_archive).exists():
        print(f"\n❌ ERROR: {location_archive} not found!")
        print("   Run 'python run_processing.py' first.")
        return False
    
    print(f"\n✅ Both archive files found")
    
    # Load data
    print("\n" + "-"*70)
    print("LOADING DATA")
    print("-"*70)
    
    df_full = pd.read_csv(full_archive, parse_dates=['datetime'])
    df_loc = pd.read_csv(location_archive)
    
    print(f"✅ Full archive: {len(df_full):,} records")
    print(f"✅ Location archive: {len(df_loc):,} locations")
    
    # Validation checks
    all_passed = True
    
    # Check 1: Data volume
    print("\n" + "-"*70)
    print("CHECK 1: DATA VOLUME")
    print("-"*70)
    
    if len(df_full) < 1000:
        print(f"⚠️  WARNING: Only {len(df_full)} records. Expected >1000.")
        print("   Data may be insufficient for predictions.")
        all_passed = False
    else:
        print(f"✅ Sufficient data: {len(df_full):,} records")
    
    # Check 2: Missing values
    print("\n" + "-"*70)
    print("CHECK 2: MISSING VALUES")
    print("-"*70)
    
    critical_columns = [
        'datetime', 'latitude', 'longitude', 'no2_troposphere',
        'solar_zenith_angle', 'cloud_fraction', 'terrain_height_m'
    ]
    
    missing_found = False
    for col in critical_columns:
        n_missing = df_full[col].isnull().sum()
        if n_missing > 0:
            pct_missing = (n_missing / len(df_full)) * 100
            print(f"⚠️  {col}: {n_missing:,} missing ({pct_missing:.1f}%)")
            missing_found = True
            all_passed = False
    
    if not missing_found:
        print("✅ No missing values in critical columns")
    
    # Check 3: Data ranges
    print("\n" + "-"*70)
    print("CHECK 3: DATA RANGES")
    print("-"*70)
    
    checks = [
        ('latitude', -90, 90),
        ('longitude', -180, 180),
        ('solar_zenith_angle', 0, 90),
        ('cloud_fraction', 0, 1),
        ('no2_troposphere', 0, 1e18)
    ]
    
    range_issues = False
    for col, min_val, max_val in checks:
        actual_min = df_full[col].min()
        actual_max = df_full[col].max()
        
        if actual_min < min_val or actual_max > max_val:
            print(f"⚠️  {col}: [{actual_min:.2e}, {actual_max:.2e}] outside expected [{min_val}, {max_val}]")
            range_issues = True
            all_passed = False
        else:
            print(f"✅ {col}: [{actual_min:.2e}, {actual_max:.2e}]")
    
    # Check 4: Temporal coverage
    print("\n" + "-"*70)
    print("CHECK 4: TEMPORAL COVERAGE")
    print("-"*70)
    
    date_min = df_full['datetime'].min()
    date_max = df_full['datetime'].max()
    duration_days = (date_max - date_min).days
    
    print(f"Start date: {date_min}")
    print(f"End date: {date_max}")
    print(f"Duration: {duration_days} days")
    
    if duration_days < 1:
        print("⚠️  WARNING: Less than 1 day of data")
        all_passed = False
    elif duration_days < 7:
        print("⚠️  WARNING: Less than 1 week of data. More data recommended.")
    else:
        print(f"✅ Good temporal coverage: {duration_days} days")
    
    # Check 5: Spatial coverage
    print("\n" + "-"*70)
    print("CHECK 5: SPATIAL COVERAGE")
    print("-"*70)
    
    lat_min, lat_max = df_full['latitude'].min(), df_full['latitude'].max()
    lon_min, lon_max = df_full['longitude'].min(), df_full['longitude'].max()
    
    lat_range = lat_max - lat_min
    lon_range = lon_max - lon_min
    
    print(f"Latitude: {lat_min:.2f}° to {lat_max:.2f}° (range: {lat_range:.2f}°)")
    print(f"Longitude: {lon_min:.2f}° to {lon_max:.2f}° (range: {lon_range:.2f}°)")
    print(f"Unique locations: {len(df_loc):,}")
    
    if lat_range < 1 or lon_range < 1:
        print("⚠️  WARNING: Limited spatial coverage")
        all_passed = False
    else:
        print("✅ Good spatial coverage")
    
    # Check 6: NO2 statistics
    print("\n" + "-"*70)
    print("CHECK 6: NO2 STATISTICS")
    print("-"*70)
    
    no2_stats = df_full['no2_troposphere'].describe()
    print(f"Mean: {no2_stats['mean']:.2e} molecules/cm²")
    print(f"Median: {no2_stats['50%']:.2e} molecules/cm²")
    print(f"Std Dev: {no2_stats['std']:.2e} molecules/cm²")
    print(f"Min: {no2_stats['min']:.2e} molecules/cm²")
    print(f"Max: {no2_stats['max']:.2e} molecules/cm²")
    
    # Typical range: 1e14 to 1e17 molecules/cm²
    if no2_stats['mean'] < 1e14 or no2_stats['mean'] > 1e17:
        print("⚠️  WARNING: Mean NO2 outside typical range (1e14 - 1e17)")
        all_passed = False
    else:
        print("✅ NO2 values in expected range")
    
    # Check 7: Feature completeness
    print("\n" + "-"*70)
    print("CHECK 7: FEATURE COMPLETENESS")
    print("-"*70)
    
    required_features = [
        'hour', 'day_of_year', 'month', 'hour_sin', 'hour_cos',
        'solar_zenith_angle', 'viewing_zenith_angle', 'amf_geometric',
        'surface_pressure_hPa', 'terrain_height_m', 'cloud_fraction'
    ]
    
    missing_features = [f for f in required_features if f not in df_full.columns]
    
    if missing_features:
        print(f"⚠️  Missing features: {missing_features}")
        all_passed = False
    else:
        print(f"✅ All {len(required_features)} required features present")
    
    # Check 8: Location statistics
    print("\n" + "-"*70)
    print("CHECK 8: LOCATION STATISTICS")
    print("-"*70)
    
    obs_per_location = df_loc['n_observations'].describe()
    print(f"Observations per location:")
    print(f"  Mean: {obs_per_location['mean']:.1f}")
    print(f"  Median: {obs_per_location['50%']:.1f}")
    print(f"  Min: {obs_per_location['min']:.0f}")
    print(f"  Max: {obs_per_location['max']:.0f}")
    
    if obs_per_location['mean'] < 2:
        print("⚠️  WARNING: Low observations per location. May affect predictions.")
        all_passed = False
    else:
        print("✅ Good observation density")
    
    # Final summary
    print("\n" + "="*70)
    print("VALIDATION SUMMARY")
    print("="*70)
    
    if all_passed:
        print("\n✅ ALL CHECKS PASSED!")
        print("   Data is ready for prediction modeling.")
    else:
        print("\n⚠️  SOME CHECKS FAILED")
        print("   Review warnings above. Data may still be usable but with limitations.")
    
    # Additional statistics
    print("\n" + "-"*70)
    print("ADDITIONAL STATISTICS")
    print("-"*70)
    
    print(f"\nFile sizes:")
    full_size = Path(full_archive).stat().st_size / 1024**2
    loc_size = Path(location_archive).stat().st_size / 1024**2
    print(f"  Full archive: {full_size:.2f} MB")
    print(f"  Location archive: {loc_size:.2f} MB")
    
    print(f"\nData density:")
    print(f"  Records per day: {len(df_full) / max(duration_days, 1):.0f}")
    print(f"  Records per location: {len(df_full) / len(df_loc):.1f}")
    
    print(f"\nQuality metrics:")
    print(f"  Mean cloud fraction: {df_full['cloud_fraction'].mean():.3f}")
    print(f"  Mean solar zenith angle: {df_full['solar_zenith_angle'].mean():.1f}°")
    
    return all_passed


if __name__ == "__main__":
    validate_archives()
