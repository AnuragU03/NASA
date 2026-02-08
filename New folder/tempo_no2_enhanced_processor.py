"""
TEMPO NO2 L3 Enhanced Data Processing Pipeline
Based on TEMPO NO2 ATBD v1.0 (DOI: 10.5067/WX026254FI2U)

Complete implementation with all ATBD calculations and prediction features
"""

import numpy as np
import netCDF4 as nc
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class EnhancedTEMPONO2Processor:
    """Enhanced TEMPO NO2 processor with complete ATBD implementation"""
    
    def __init__(self, nrt_folder, v04_folder):
        self.nrt_folder = Path(nrt_folder)
        self.v04_folder = Path(v04_folder)
        self.processed_data = []
        
        # ATBD Quality thresholds
        self.CLOUD_FRACTION_THRESHOLD = 0.2
        self.MAIN_QA_FLAG_GOOD = 0
        self.AMF_GEO_THRESHOLD = 6
        self.SZA_THRESHOLD = 70
        
        print("Enhanced TEMPO NO2 Processor initialized")
        print(f"NRT folder: {self.nrt_folder}")
        print(f"V04 folder: {self.v04_folder}")
    
    def get_nc_files(self, limit_per_folder=None):
        """Collect all .nc files"""
        nrt_files = sorted(self.nrt_folder.glob("*.nc"))
        v04_files = sorted(self.v04_folder.glob("*.nc"))
        
        if limit_per_folder:
            nrt_files = nrt_files[:limit_per_folder]
            v04_files = v04_files[:limit_per_folder]
        
        print(f"\nFound {len(nrt_files)} NRT + {len(v04_files)} V04 = {len(nrt_files) + len(v04_files)} files")
        return nrt_files + v04_files
    
    def read_nc_file(self, filepath):
        """Read TEMPO NO2 L3 NetCDF with all variables"""
        try:
            ds = nc.Dataset(filepath, 'r')
            
            geolocation = {
                'latitude': ds.variables['latitude'][:],
                'longitude': ds.variables['longitude'][:],
                'time': ds.variables['time'][:],
                'solar_zenith_angle': ds.groups['geolocation'].variables['solar_zenith_angle'][:],
                'viewing_zenith_angle': ds.groups['geolocation'].variables['viewing_zenith_angle'][:],
                'relative_azimuth_angle': ds.groups['geolocation'].variables['relative_azimuth_angle'][:]
            }
            
            product = {
                'vertical_column_troposphere': ds.groups['product'].variables['vertical_column_troposphere'][:],
                'vertical_column_stratosphere': ds.groups['product'].variables['vertical_column_stratosphere'][:],
                'vertical_column_troposphere_uncertainty': ds.groups['product'].variables['vertical_column_troposphere_uncertainty'][:],
                'main_data_quality_flag': ds.groups['product'].variables['main_data_quality_flag'][:]
            }
            
            support = {
                'eff_cloud_fraction': ds.groups['support_data'].variables['eff_cloud_fraction'][:],
                'amf_troposphere': ds.groups['support_data'].variables['amf_troposphere'][:],
                'amf_stratosphere': ds.groups['support_data'].variables['amf_stratosphere'][:],
                'surface_pressure': ds.groups['support_data'].variables['surface_pressure'][:],
                'tropopause_pressure': ds.groups['support_data'].variables['tropopause_pressure'][:],
                'terrain_height': ds.groups['support_data'].variables['terrain_height'][:],
                'albedo': ds.groups['support_data'].variables['albedo'][:],
                'fitted_slant_column': ds.groups['support_data'].variables['fitted_slant_column'][:],
                'snow_ice_fraction': ds.groups['support_data'].variables['snow_ice_fraction'][:]
            }
            
            metadata = {
                'filename': filepath.name,
                'processing_date': ds.getncattr('date_created') if 'date_created' in ds.ncattrs() else None
            }
            
            ds.close()
            return geolocation, product, support, metadata
            
        except Exception as e:
            print(f"Error reading {filepath.name}: {e}")
            return None, None, None, None
    
    def calculate_geometric_amf(self, sza, vza):
        """Calculate geometric AMF (ATBD Section 3.1.3.1)"""
        sza_rad = np.deg2rad(sza)
        vza_rad = np.deg2rad(vza)
        return 1.0 / np.cos(sza_rad) + 1.0 / np.cos(vza_rad)
    
    def calculate_scattering_weights(self, sza, vza, raa):
        """Calculate scattering geometry weights for atmospheric corrections"""
        sza_rad = np.deg2rad(sza)
        vza_rad = np.deg2rad(vza)
        raa_rad = np.deg2rad(raa)
        
        # Scattering angle (ATBD Section 3.1.3)
        cos_scatter = -np.cos(sza_rad) * np.cos(vza_rad) + \
                       np.sin(sza_rad) * np.sin(vza_rad) * np.cos(raa_rad)
        scatter_angle = np.rad2deg(np.arccos(np.clip(cos_scatter, -1, 1)))
        
        return scatter_angle
    
    def apply_quality_filters(self, geolocation, product, support):
        """Apply ATBD Section 4.1 quality filters"""
        mask = np.ones(product['vertical_column_troposphere'].shape, dtype=bool)
        
        # Quality flag
        mask &= (product['main_data_quality_flag'] == self.MAIN_QA_FLAG_GOOD)
        
        # Cloud fraction
        mask &= (support['eff_cloud_fraction'] < self.CLOUD_FRACTION_THRESHOLD)
        
        # Solar zenith angle
        mask &= (geolocation['solar_zenith_angle'] < self.SZA_THRESHOLD)
        
        # Geometric AMF
        amf_geo = self.calculate_geometric_amf(
            geolocation['solar_zenith_angle'],
            geolocation['viewing_zenith_angle']
        )
        mask &= (amf_geo < self.AMF_GEO_THRESHOLD)
        
        # Valid values
        mask &= ~np.isnan(product['vertical_column_troposphere'])
        mask &= (product['vertical_column_troposphere'] >= 0)
        
        # Snow/ice
        mask &= (support['snow_ice_fraction'] < 0.5)
        
        valid_pct = (np.sum(mask) / mask.size) * 100
        print(f"  Quality: {valid_pct:.1f}% passed")
        
        return mask
    
    def calculate_total_column(self, product):
        """Calculate total NO2 (ATBD Section 4.2)"""
        return product['vertical_column_troposphere'] + product['vertical_column_stratosphere']
    
    def convert_time(self, time_seconds):
        """Convert TEMPO time to datetime"""
        reference = datetime(1980, 1, 6, 0, 0, 0)
        return reference + timedelta(seconds=float(time_seconds))
    
    def extract_temporal_features(self, dt):
        """Extract temporal features for prediction"""
        return {
            'year': dt.year,
            'month': dt.month,
            'day': dt.day,
            'hour': dt.hour,
            'minute': dt.minute,
            'day_of_year': dt.timetuple().tm_yday,
            'day_of_week': dt.weekday(),
            'is_weekend': 1 if dt.weekday() >= 5 else 0,
            'hour_sin': np.sin(2 * np.pi * dt.hour / 24),
            'hour_cos': np.cos(2 * np.pi * dt.hour / 24),
            'month_sin': np.sin(2 * np.pi * dt.month / 12),
            'month_cos': np.cos(2 * np.pi * dt.month / 12)
        }
    
    def process_file(self, filepath):
        """Complete processing pipeline"""
        print(f"\nProcessing: {filepath.name}")
        
        geolocation, product, support, metadata = self.read_nc_file(filepath)
        if geolocation is None:
            return None
        
        quality_mask = self.apply_quality_filters(geolocation, product, support)
        total_column = self.calculate_total_column(product)
        
        # Calculate additional metrics
        amf_geo = self.calculate_geometric_amf(
            geolocation['solar_zenith_angle'],
            geolocation['viewing_zenith_angle']
        )
        
        scatter_angle = self.calculate_scattering_weights(
            geolocation['solar_zenith_angle'],
            geolocation['viewing_zenith_angle'],
            geolocation['relative_azimuth_angle']
        )
        
        # Create meshgrid for lat/lon
        lon_grid, lat_grid = np.meshgrid(geolocation['longitude'], geolocation['latitude'])
        
        # Expand to match 3D shape if needed
        if quality_mask.ndim == 3:
            lon_grid = np.broadcast_to(lon_grid, quality_mask.shape)
            lat_grid = np.broadcast_to(lat_grid, quality_mask.shape)
        
        valid_data = {
            'filename': metadata['filename'],
            'processing_date': metadata['processing_date'],
            'latitude': lat_grid[quality_mask],
            'longitude': lon_grid[quality_mask],
            'time': geolocation['time'][0] if geolocation['time'].size == 1 else geolocation['time'],
            'solar_zenith_angle': geolocation['solar_zenith_angle'][quality_mask],
            'viewing_zenith_angle': geolocation['viewing_zenith_angle'][quality_mask],
            'relative_azimuth_angle': geolocation['relative_azimuth_angle'][quality_mask],
            'no2_trop': product['vertical_column_troposphere'][quality_mask],
            'no2_strat': product['vertical_column_stratosphere'][quality_mask],
            'no2_total': total_column[quality_mask],
            'no2_trop_uncertainty': product['vertical_column_troposphere_uncertainty'][quality_mask],
            'cloud_fraction': support['eff_cloud_fraction'][quality_mask],
            'amf_trop': support['amf_troposphere'][quality_mask],
            'amf_strat': support['amf_stratosphere'][quality_mask],
            'amf_geo': amf_geo[quality_mask],
            'scatter_angle': scatter_angle[quality_mask],
            'surface_pressure': support['surface_pressure'][quality_mask],
            'tropopause_pressure': support['tropopause_pressure'][quality_mask],
            'terrain_height': support['terrain_height'][quality_mask],
            'albedo': support['albedo'][quality_mask],
            'slant_column': support['fitted_slant_column'][quality_mask],
            'snow_ice_fraction': support['snow_ice_fraction'][quality_mask]
        }
        
        print(f"  Extracted {len(valid_data['latitude'])} valid measurements")
        return valid_data
    
    def process_all_files(self, limit_per_folder=None):
        """Process all files"""
        files = self.get_nc_files(limit_per_folder=limit_per_folder)
        
        print("\n" + "="*60)
        print("STARTING BATCH PROCESSING")
        print("="*60)
        
        all_data = []
        for i, filepath in enumerate(files, 1):
            print(f"\n[{i}/{len(files)}]", end=" ")
            valid_data = self.process_file(filepath)
            if valid_data is not None and len(valid_data['latitude']) > 0:
                all_data.append(valid_data)
        
        print("\n" + "="*60)
        print("PROCESSING COMPLETE")
        print("="*60)
        
        self.processed_data = all_data
        return all_data
    
    def create_dataframe(self):
        """Convert to pandas DataFrame with prediction features (vectorized)"""
        if not self.processed_data:
            print("No processed data. Run process_all_files() first.")
            return None
        
        print("\nCreating unified DataFrame...")
        dfs = []
        
        for idx, file_data in enumerate(self.processed_data, 1):
            print(f"  Processing file {idx}/{len(self.processed_data)}...", end='\r')
            
            n_points = len(file_data['latitude'])
            if n_points == 0:
                continue
            
            # Time is scalar for the whole file
            dt = self.convert_time(file_data['time'])
            temporal_features = self.extract_temporal_features(dt)
            
            # Create DataFrame directly from arrays (vectorized)
            file_df = pd.DataFrame({
                'filename': file_data['filename'],
                'processing_date': file_data['processing_date'],
                'latitude': file_data['latitude'],
                'longitude': file_data['longitude'],
                'time_seconds': file_data['time'],
                'datetime': dt,
                'year': temporal_features['year'],
                'month': temporal_features['month'],
                'day': temporal_features['day'],
                'hour': temporal_features['hour'],
                'minute': temporal_features['minute'],
                'day_of_year': temporal_features['day_of_year'],
                'day_of_week': temporal_features['day_of_week'],
                'is_weekend': temporal_features['is_weekend'],
                'hour_sin': temporal_features['hour_sin'],
                'hour_cos': temporal_features['hour_cos'],
                'month_sin': temporal_features['month_sin'],
                'month_cos': temporal_features['month_cos'],
                'solar_zenith_angle': file_data['solar_zenith_angle'],
                'viewing_zenith_angle': file_data['viewing_zenith_angle'],
                'relative_azimuth_angle': file_data['relative_azimuth_angle'],
                'amf_geometric': file_data['amf_geo'],
                'scatter_angle': file_data['scatter_angle'],
                'no2_troposphere': file_data['no2_trop'],
                'no2_stratosphere': file_data['no2_strat'],
                'no2_total': file_data['no2_total'],
                'no2_trop_uncertainty': file_data['no2_trop_uncertainty'],
                'cloud_fraction': file_data['cloud_fraction'],
                'amf_troposphere': file_data['amf_trop'],
                'amf_stratosphere': file_data['amf_strat'],
                'surface_pressure_hPa': file_data['surface_pressure'],
                'tropopause_pressure_hPa': file_data['tropopause_pressure'],
                'terrain_height_m': file_data['terrain_height'],
                'surface_albedo': file_data['albedo'],
                'slant_column': file_data['slant_column'],
                'snow_ice_fraction': file_data['snow_ice_fraction']
            })
            
            dfs.append(file_df)
        
        print("\n  Concatenating all files...")
        df = pd.concat(dfs, ignore_index=True, copy=False)
        del dfs  # Free memory
        
        print("  Sorting by datetime...")
        df.sort_values('datetime', inplace=True, ignore_index=True)
        
        print(f"\n  Created DataFrame with {len(df):,} records")
        
        return df
    
    def create_location_timeseries(self, df, resolution=0.05):
        """Create time-series archive by location (vectorized)"""
        print(f"\nCreating location-based time-series at {resolution}° resolution...")
        
        # Grid coordinates
        df['lat_grid'] = (df['latitude'] / resolution).round() * resolution
        df['lon_grid'] = (df['longitude'] / resolution).round() * resolution
        
        # Vectorized aggregation
        print("  Aggregating by location...")
        location_df = df.groupby(['lat_grid', 'lon_grid'], as_index=False).agg({
            'datetime': ['min', 'max', 'count'],
            'no2_troposphere': ['mean', 'std', 'min', 'max'],
            'terrain_height_m': 'mean',
            'surface_pressure_hPa': 'mean',
            'cloud_fraction': 'mean'
        })
        
        # Flatten column names
        location_df.columns = ['latitude', 'longitude', 'first_observation', 'last_observation', 
                               'n_observations', 'mean_no2_trop', 'std_no2_trop', 'min_no2_trop', 
                               'max_no2_trop', 'mean_terrain_height', 'mean_surface_pressure', 
                               'mean_cloud_fraction']
        
        print(f"  Created time-series for {len(location_df):,} unique locations")
        return location_df
    
    def save_archive(self, df, output_path):
        """Save processed archive"""
        df.to_csv(output_path, index=False)
        size_mb = Path(output_path).stat().st_size / 1024**2
        print(f"  Saved: {output_path} ({size_mb:.2f} MB)")


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    
    processor = EnhancedTEMPONO2Processor(
        nrt_folder=r"C:\Users\anura\Desktop\HACKTHON\NASA\TEMPO_NO2_L3_NRT_V02-20250922_174919",
        v04_folder=r"C:\Users\anura\Desktop\HACKTHON\NASA\TEMPO_NO2_L3_V04-20250922_174759"
    )
    
    # Process all files
    processed_data = processor.process_all_files()
    
    # Create full DataFrame with prediction features
    df = processor.create_dataframe()
    
    # Create location-based time-series
    location_ts = processor.create_location_timeseries(df, resolution=0.05)
    
    # Save archives
    processor.save_archive(df, 'tempo_no2_full_archive_enhanced.csv')
    processor.save_archive(location_ts, 'tempo_no2_location_timeseries.csv')
    
    # Summary statistics
    print("\n" + "="*60)
    print("SUMMARY STATISTICS")
    print("="*60)
    print(f"\nTropospheric NO2 (molecules/cm²):")
    print(df['no2_troposphere'].describe())
    print(f"\nTemporal coverage:")
    print(f"  Start: {df['datetime'].min()}")
    print(f"  End: {df['datetime'].max()}")
    print(f"  Duration: {(df['datetime'].max() - df['datetime'].min()).days} days")
    print(f"\nSpatial coverage:")
    print(f"  Latitude: {df['latitude'].min():.2f}° to {df['latitude'].max():.2f}°")
    print(f"  Longitude: {df['longitude'].min():.2f}° to {df['longitude'].max():.2f}°")
    print(f"\nPrediction-ready features: {len(df.columns)} columns")
