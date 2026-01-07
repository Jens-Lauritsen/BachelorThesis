import pandas as pd
import os
import glob
import re

INPUT_DIRECTORY = "/root/projects/DAQ-publisher" 
OUTPUT_FILENAME = "master_daq_dataset.csv"

def extract_timestamp(filename):
    match = re.search(r'fifo-(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})', filename)
    if match:
        timestamp_str = match.group(1).replace('_', ' ')
        return pd.to_datetime(timestamp_str, format='%Y-%m-%d %H-%M-%S')
    return None

def aggregate_data():
    
    search_path = os.path.join(INPUT_DIRECTORY, 'fifo-*.csv')
    all_files = glob.glob(search_path)
    
    if not all_files:
        print(f"Error: No CSV files found matching 'fifo-*.csv' in {INPUT_DIRECTORY}")
        return

    print(f"Found {len(all_files)} data snapshots to aggregate.")
    
    data_frames = []
    
    for file_path in all_files:
        try:
            df = pd.read_csv(file_path)
            
            filename = os.path.basename(file_path)

            absolute_start_time = extract_timestamp(filename)
            

            df['CaptureID'] = filename 
            
            if absolute_start_time is not None:
                time_delta = pd.to_timedelta(df['RelativeTime_s'], unit='s')
                df['AbsoluteTime'] = absolute_start_time + time_delta
                
            df.rename(columns={'SampleValue': 'Voltage_V'}, inplace=True)
            
            df = df[['CaptureID', 'AbsoluteTime', 'RelativeTime_s', 'Voltage_V']]
            
            data_frames.append(df)
            
        except Exception as e:
            print(f"Skipping file {file_path} due to error: {e}")
            continue

    if not data_frames:
        print("No valid data frames were processed.")
        return

    master_df = pd.concat(data_frames, ignore_index=True)
    
    output_path = os.path.join(INPUT_DIRECTORY, OUTPUT_FILENAME)
    master_df.to_csv(output_path, index=False)

    print("-" * 50)
    print(f"Successfully aggregated {len(data_frames)} snapshots.")
    print(f"Total samples in master dataset: {len(master_df)}")
    print(f"Master file saved to: {output_path}")
    print("-" * 50)


if __name__ == "__main__":
    aggregate_data()
