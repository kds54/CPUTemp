#! /home/sb4/venv/bin/python3
#  sb4CPUTemp.py

"""
Raspberry Pi CPU Temperature Monitor
Logs CPU temperature to InfluxDB and local file
"""

import os
import time
from datetime import datetime
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

# InfluxDB Configuration
INFLUX_URL = "http://hensler.ddns.net:8086"
INFLUX_TOKEN = "ZL76Sj5_OljxgwH3RpDgME8p86daHM6y4e2npbPJhuMP-rHAx2pYYHXeGtW3mVqt49EcODl5ssDn6Lrt8YiNTw=="
INFLUX_ORG = "MyOrganization"
INFLUX_BUCKET = "sb4"

# Local log file configuration
LOG_FILE = "/home/sb4/venv/CPUTemp/CPUTempLoop_Log.txt"
MAX_LOG_ENTRIES = 100

def get_cpu_temp_fahrenheit():
    """Get CPU temperature in Fahrenheit from Raspberry Pi"""
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            temp_celsius = float(f.read()) / 1000.0
            temp_fahrenheit = (temp_celsius * 9/5) + 32
            return round(temp_fahrenheit)
    except Exception as e:
        print(f"Error reading CPU temperature: {e}")
        return None

def write_to_influxdb(temperature, timestamp_str):
    """Write temperature data to InfluxDB"""
    try:
        client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
        write_api = client.write_api(write_options=SYNCHRONOUS)
        
        point = Point("cpu_temperature") \
            .field("temperature_f", temperature) \
            .field("timestamp", timestamp_str)
        
        write_api.write(bucket=INFLUX_BUCKET, record=point)
        client.close()
        print(f"Successfully wrote to InfluxDB: {temperature}°F at {timestamp_str}")
        return True
    except Exception as e:
        print(f"Error writing to InfluxDB: {e}")
        return False

def write_to_log_file(temperature, timestamp_str):
    """Write temperature data to local log file, keeping only last 100 entries"""
    try:
        log_entry = f"{timestamp_str} {temperature}°F\n"
        
        # Read existing entries if file exists
        existing_entries = []
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, 'r') as f:
                existing_entries = f.readlines()
        
        # Add new entry at the top
        all_entries = [log_entry] + existing_entries
        
        # Keep only the last MAX_LOG_ENTRIES entries
        if len(all_entries) > MAX_LOG_ENTRIES:
            all_entries = all_entries[:MAX_LOG_ENTRIES]
        
        # Write back to file
        with open(LOG_FILE, 'w') as f:
            f.writelines(all_entries)
        
        print(f"Successfully wrote to log file: {temperature}°F at {timestamp_str}")
        return True
    except Exception as e:
        print(f"Error writing to log file: {e}")
        return False

def main():
    """Main function to read temperature and log data"""
    # Get current timestamp
    now = datetime.now()
    timestamp_str = now.strftime("%Y-%m-%d_%H:%M:%S")
    
    # Get CPU temperature
    temperature = get_cpu_temp_fahrenheit()
    if temperature is None:
        print("Failed to read CPU temperature")
        return
    
    print(f"CPU Temperature: {temperature}°F at {timestamp_str}")
    
    # Write to InfluxDB
    influx_success = write_to_influxdb(temperature, timestamp_str)
    
    # Write to local log file
    log_success = write_to_log_file(temperature, timestamp_str)
    
    if influx_success and log_success:
        print("Data successfully logged to both InfluxDB and local file")
    elif influx_success:
        print("Data logged to InfluxDB only (local file failed)")
    elif log_success:
        print("Data logged to local file only (InfluxDB failed)")
    else:
        print("Failed to log data to both destinations")

if __name__ == "__main__":
    while True:
        main()
        time.sleep(3600) #Wait for 1 hour