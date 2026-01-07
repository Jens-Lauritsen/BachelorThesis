
try:
    from smbus2 import SMBus
    _HAS_SMBUS2 = True
except Exception:

    _HAS_SMBUS2 = False

    class SMBus:
        def __init__(self, *args, **kwargs):
            raise ImportError(
                "smbus2 is not installed. Install it with `pip install smbus2` "
                "or run in an environment that provides I2C SMBus support."
            )
import struct
import subprocess
import time

import _24b8vin_data as data 

MAX_FIFO_SAMPLES = 6000 
MAX_FIFO_BYTES = MAX_FIFO_SAMPLES * data.ANALOG_VAL_SIZE
DEVICE_ID = '0'

def run_cli_command(args, check=True):
    COMMAND = "24b8vin"
    return subprocess.run([COMMAND, DEVICE_ID] + args, check=check, text=True, capture_output=True)


class SM24b8vin:
    def __init__(self, stack=0, i2c=1):
        self._hw_address = data.SLAVE_OWN_ADDRESS_BASE + stack
        self._i2c_bus_no = i2c
        self.bus = SMBus(self._i2c_bus_no)

    def _get_block_data(self, address, length):
        return self.bus.read_i2c_block_data(self._hw_address, address, length)

    def read_fifo_bulk(self, max_samples=MAX_FIFO_SAMPLES):
        read_bytes = min(max_samples * data.ANALOG_VAL_SIZE, MAX_FIFO_BYTES)
        
        try:
            raw_buffer = self._get_block_data(data.I2C_MEM.I2C_MEM_SAVE_FIFO, read_bytes)
            
            samples = [
                struct.unpack('<f', bytes(raw_buffer[i:i+4]))[0]
                for i in range(0, len(raw_buffer), 4)
            ]
            return samples
            
        except Exception as e:
            return []

    def configure_and_start(self, rate_code=5):
        """Configures the card for max rate (8 kSPS) and starts continuous capture."""
        # Rate code 5 = 8000 SPS
        
        print("1. Setting DAQ HAT to 8 kSPS...")
        run_cli_command(['srwr', str(rate_code)], check=True) 

        print("2. Configuring continuous capture (Channel 1, 6000 samples)...")
        run_cli_command(['scfgwr', '1', str(MAX_FIFO_SAMPLES), '0.0'], check=True) 
        
        print("3. Starting capture...")
        run_cli_command(['start', '1'], check=True)
        print("DAQ HAT is streaming data at 8 kSPS.")

    def stop_capture(self):
      
        try:

            run_cli_command(['start', '0'], check=False) 
        except Exception:
            pass