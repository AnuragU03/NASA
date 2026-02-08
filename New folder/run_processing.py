"""
Quick-Start Script for TEMPO NO2 Processing
Run this to process all data and create prediction-ready archives
"""

from tempo_no2_enhanced_processor import EnhancedTEMPONO2Processor
import pandas as pd

def main():
    print("="*70)
    print("TEMPO NO2 DATA PROCESSING - QUICK START")
    print("="*70)
    
    # Initialize processor
    processor = EnhancedTEMPONO2Processor(
        nrt_folder=r"C:\Users\anura\Desktop\HACKTHON\NASA\TEMPO_NO2_L3_NRT_V02-20250922_174919",
        v04_folder=r"C:\Users\anura\Desktop\HACKTHON\NASA\TEMPO_NO2_L3_V04-20250922_174759"
    )
    
    # Step 1: Process NetCDF files (2 from each folder to avoid memory issues)
    print("\n[STEP 1/5] Processing NetCDF files...")
    print("NOTE: Processing 2 files per folder. Increase limit_per_folder for more data.")
    processed_data = processor.process_all_files(limit_per_folder=2)
    
    # Step 2: Create full DataFrame
    print("\n[STEP 2/5] Creating full DataFrame...")
    df_full = processor.create_dataframe()
    
    if df_full is None or len(df_full) == 0:
        print("ERROR: No data processed. Check file paths and data quality.")
        return
    
    # Step 3: Create location time-series
    print("\n[STEP 3/5] Creating location time-series...")
    df_locations = processor.create_location_timeseries(df_full, resolution=0.05)
    
    # Step 4: Save archives
    print("\n[STEP 4/5] Saving archives...")
    processor.save_archive(df_full, 'tempo_no2_full_archive_enhanced.csv')
    processor.save_archive(df_locations, 'tempo_no2_location_timeseries.csv')
    
    # Step 5: Display summary
    print("\n[STEP 5/5] Summary Statistics")
    print("="*70)
    
    print(f"\n📊 DATA OVERVIEW:")
    print(f"   Total measurements: {len(df_full):,}")
    print(f"   Unique locations: {len(df_locations):,}")
    print(f"   Date range: {df_full['datetime'].min()} to {df_full['datetime'].max()}")
    print(f"   Duration: {(df_full['datetime'].max() - df_full['datetime'].min()).days} days")
    
    print(f"\n🌍 SPATIAL COVERAGE:")
    print(f"   Latitude: {df_full['latitude'].min():.2f}° to {df_full['latitude'].max():.2f}°")
    print(f"   Longitude: {df_full['longitude'].min():.2f}° to {df_full['longitude'].max():.2f}°")
    
    print(f"\n🔬 NO2 STATISTICS (molecules/cm²):")
    print(f"   Mean: {df_full['no2_troposphere'].mean():.2e}")
    print(f"   Median: {df_full['no2_troposphere'].median():.2e}")
    print(f"   Std Dev: {df_full['no2_troposphere'].std():.2e}")
    print(f"   Min: {df_full['no2_troposphere'].min():.2e}")
    print(f"   Max: {df_full['no2_troposphere'].max():.2e}")
    
    print(f"\n📁 OUTPUT FILES:")
    print(f"   ✓ tempo_no2_full_archive_enhanced.csv")
    print(f"   ✓ tempo_no2_location_timeseries.csv")
    
    print(f"\n✅ PROCESSING COMPLETE!")
    print("="*70)
    
    # Quick data preview
    print("\n📋 SAMPLE DATA (first 5 rows):")
    print(df_full[['datetime', 'latitude', 'longitude', 'no2_troposphere', 
                   'cloud_fraction', 'solar_zenith_angle']].head())
    
    print("\n📋 LOCATION SUMMARY (first 5 locations):")
    print(df_locations[['latitude', 'longitude', 'n_observations', 
                        'mean_no2_trop', 'std_no2_trop']].head())

if __name__ == "__main__":
    main()
