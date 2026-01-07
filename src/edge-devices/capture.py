import subprocess
import time
import os

DEVICE_ID = '0'
SAMPLE_COUNT = 4000
SAMPLE_RATE_SPS = 8000
TIME_INTERVAL_S = 1 / SAMPLE_RATE_SPS
ABSOLUTE_PATH_TO_24B8VIN = "/usr/local/bin/24b8vin" 

def run_cli_command(args, check=True):
    COMMAND = ABSOLUTE_PATH_TO_24B8VIN
    DEVICE_ID = '0'
    return subprocess.run([COMMAND, DEVICE_ID] + args, check=check, text=True, capture_output=True)

def run_command(args, check=True):
    return subprocess.run([COMMAND, DEVICE_ID] + args, check=check, text=True, capture_output=True)

def get_fifo_level():
    try:
        result = run_command(['fifolvl'], check=True)
        return int(result.stdout.strip())
    except Exception:
        return 0
# ...
def run_cli_command(args, check=True):
    
def capture_data():

    while get_fifo_level() < SAMPLE_COUNT:
        time.sleep(0.001)

    print("Done capture. Starting FAST bulk read process...")

    try:
        # **CRITICAL CHANGE: Use a single command to read all 4000 samples**
        # Assuming 'fifordall' is the command (check your utility's documentation)
        result = run_command(['fifordall'], check=True) 
        
        # The result.stdout should contain 4000 samples, one per line
        samples = result.stdout.strip().split('\n')
        
        with open(current_filename, 'w') as f:
            f.write("RelativeTime_s,SampleValue\n")
            
            start_read_time = time.time()
            
            for i, sample_value in enumerate(samples):
                relative_time = i * TIME_INTERVAL_S
                f.write(f"{relative_time:.4f},{sample_value}\n")
            
        end_read_time = time.time()
        print(f"Done reading {len(samples)} samples.")
        print(f"Read and write duration: {end_read_time - start_read_time:.2f} seconds.")
        
    except subprocess.CalledProcessError:
        print(f"ERROR: Bulk read failed. Data file may be incomplete.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
if __name__ == "__main__":
    
    INTERVAL_SECONDS = 10 
    
    print(f"Starting DAQ capture loop. Running script every {INTERVAL_SECONDS} seconds...")

    while True:
        start_time = time.time()
        
        try:
            capture_data()
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Full cycle ran successfully.")
            
        except subprocess.CalledProcessError as e:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] ERROR during capture. The external command failed:")
            print(e.stderr)
            
        end_time = time.time()
        execution_time = end_time - start_time
        
        sleep_time = INTERVAL_SECONDS - execution_time
        
        if sleep_time > 0:
            print(f"Successfully met interval. Sleeping for {sleep_time:.2f} seconds...")
            time.sleep(sleep_time)