import os
import time
import datetime
import csv
import sys
import threading
from pathlib import Path

import py_24b8vin as daq 

SAMPLE_RATE_SPS = 8000
DT_LIVE = 1.0 / SAMPLE_RATE_SPS
FIFO_CHUNK_SAMPLES = 4000
OUTPUT_DIR = Path("raw_data")
os.makedirs(OUTPUT_DIR, exist_ok=True)
FILE_NAME = datetime.datetime.now().strftime("hydraulic_test_raw_%Y%m%d_%H%M%S.csv")
OUTPUT_CSV = OUTPUT_DIR / FILE_NAME
TIMESTAMP_LOG = OUTPUT_DIR / "event_log.txt"

running = True
total_samples_collected = 0
start_capture_time = 0.0

def log_event():
    global running
    
    with open(TIMESTAMP_LOG, 'w') as log_file:
        log_file.write("RelativeTime_s,SystemTime_s,Event\n")
        
        while running:
            user_input = input("Action (E/Q): ").strip().lower()
            
            if user_input == 'q':
                running = False
                break
            
            elif user_input == 'e':
                if start_capture_time == 0.0:
                    print("Waiting for capture to start...")
                    continue

                current_system_time = time.time()
                relative_time = current_system_time - start_capture_time
                
                log_file.write(f"{relative_time:.6f},{current_system_time:.6f},Cavitation_Start\n")
                log_file.flush()
                
            else:
                print("Invalid input. Press [E] or [Q].")


def main_collector():
    global running, total_samples_collected, start_capture_time
    
    try:
        event_thread = threading.Thread(target=log_event)
        event_thread.start()
        
        card = daq.SM24b8vin(stack=0)
        card.configure_and_start(rate_code=5) 
        
        with open(OUTPUT_CSV, 'w', newline='', buffering=1) as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["RelativeTime_s", "Voltage_V"])
            
            start_capture_time = time.time()
            
            while running:
                raw_data = card.read_fifo_bulk(max_samples=FIFO_CHUNK_SAMPLES)
                
                if raw_data:
                    read_time = time.time()
                    
                    rows = []
                    for sample_value in raw_data:
                        relative_time = total_samples_collected * DT_LIVE
                        rows.append([f"{relative_time:.6f}", f"{sample_value:.6f}"])
                        total_samples_collected += 1
                        
                    writer.writerows(rows)

                    speed = len(raw_data) / (time.time() - read_time + 1e-6)
                    sys.stdout.write(f"\rSamples: {total_samples_collected:,} | Write Rate: {speed:,.0f} SPS")
                    sys.stdout.flush()

                else:
                    time.sleep(0.001) 

    except KeyboardInterrupt:
        print("\nInterrupted by user (Ctrl+C).")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
    
    finally:
        running = False
        if 'card' in locals():
            card.stop_capture()
        print("\n\n--- DATA COLLECTION FINISHED ---")
        print(f"Total samples collected: {total_samples_collected:,}")
        print(f"Event timestamps saved to: {TIMESTAMP_LOG}")
        if 'event_thread' in locals() and event_thread.is_alive():
             print("Waiting for event logger to exit...")
             
if __name__ == "__main__":
    main_collector()