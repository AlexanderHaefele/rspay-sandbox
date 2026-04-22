#!/users/haefele/envs/rspay-sandbox/bin/python3
"""
Radiosounding Windrose Analysis Script
Analyzes wind data from MeteoSwiss radiosounding files and creates a windrose plot.
Requires: Python 3.11 in rspay-sandbox virtual environment
"""

import sys
import os
import glob
import numpy as np
import pandas as pd
from windrose import windrose
import matplotlib.pyplot as plt


def check_environment():
    """Verify Python version and virtual environment."""
    if sys.version_info < (3, 11):
        print(f"Error: Python 3.11+ required. Current version: {sys.version}")
        sys.exit(1)
    
    venv_name = os.path.basename(sys.prefix)
    if 'rspay-sandbox' not in sys.prefix:
        print(f"Warning: Not running in rspay-sandbox environment. Current env: {sys.prefix}")
    else:
        print(f"✓ Running in {venv_name} environment (Python {sys.version.split()[0]})")


def parse_radiosounding_file(filepath):
    """
    Parse radiosounding file format used by MeteoSwiss using CSV read.
    Returns DataFrame with altitude, wind speed, wind direction, and datetime.
    Extracts datetime from filename format: fyyyymmdd.HH
    """
    # Extract datetime from filename
    filename = os.path.basename(filepath)
    # Format: fyyyymmdd.HH -> extract yyyymmdd.HH and convert to datetime
    datetime_str = filename[1:]  # Remove 'f' prefix
    datetime_obj = pd.to_datetime(datetime_str, format='%Y%m%d.%H')
    
    # Read the data using CSV reader, skipping header lines
    # Space-separated format with columns: level, altitude, direction, speed, ...
    df = pd.read_csv(
        filepath,
        skiprows=4,
        sep='\s+',
        header=None,
        usecols=[1, 2, 3],  # altitude, direction, speed columns
        names=['altitude', 'direction', 'speed'],
        na_values=999999
    )
    
    # Remove rows with missing values
    df = df.dropna()
    
    return df, datetime_obj


def main():
    """Main execution function."""
    # Check environment first
    check_environment()
    
    # Parameters
    data_dir = '/store_new/mch/msmda/radiosounding/homog_fbc21/test/'
    target_altitude_m = 5500  # meters above sea level
    tolerance_m = 100  # tolerance for altitude matching
    
    # Collect all wind data near target altitude
    all_directions = []
    all_speeds = []
    all_datetimes = []

    # Recursively find all data files
    for year_dir in sorted(glob.glob(os.path.join(data_dir, '*'))):
        if not os.path.isdir(year_dir):
            continue
        
        for filepath in sorted(glob.glob(os.path.join(year_dir, 'f*'))):
            print(f"Reading: {filepath}")  # Print progress
            try:
                df, datetime_obj = parse_radiosounding_file(filepath)
                
                if not df.empty:
                    # Find nearest altitude to target
                    nearest_idx = (df['altitude'] - target_altitude_m).abs().idxmin()
                    nearest_row = df.loc[nearest_idx]
                    all_directions.append(nearest_row['direction'])
                    all_speeds.append(nearest_row['speed'])
                    all_datetimes.append(datetime_obj)
            except Exception as e:
                continue

    # Create windrose plot
    if all_directions and all_speeds:
        fig = plt.figure(figsize=(10, 10))
        ax = fig.add_subplot(111, projection='windrose')
        
        ax.bar(all_directions, all_speeds, normed=True, opening=0.8, edgecolor='white')
        ax.set_title(f'Windrose at {target_altitude_m} m ASL\nPayerne, Switzerland', 
                     fontsize=14, fontweight='bold')
        ax.legend(title='Wind Speed (m/s)', loc='upper left', bbox_to_anchor=(1.1, 1))
        
        plt.tight_layout()
        plt.show()
        
        print(f"\nProcessed {len(all_datetimes)} records")
        print(f"First datetime: {all_datetimes[0]}")
        print(f"Last datetime: {all_datetimes[-1]}")
    else:
        print("No data found near target altitude")


if __name__ == '__main__':
    main()
