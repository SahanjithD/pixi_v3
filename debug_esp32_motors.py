#!/usr/bin/env python3
"""
Debug ESP32 serial communication
"""

import serial
import time

PORT = '/dev/ttyACM0'
BAUD = 115200

print("Connecting to ESP32...")
ser = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(2)

print("Connected! Sending test commands...")
print("="*60)

commands = [
    "FORWARD 80",
    "STOP",
    "BACKWARD 60", 
    "STOP",
    "LEFT 70",
    "STOP",
    "RIGHT 80",
    "STOP"
]

for cmd in commands:
    print(f"\n→ Sending: {cmd}")
    ser.write(f"{cmd}\n".encode())
    ser.flush()
    
    # Wait for response
    time.sleep(0.5)
    
    # Read all available data
    while ser.in_waiting > 0:
        response = ser.readline().decode('utf-8', errors='ignore').strip()
        if response:
            print(f"← Received: {response}")
    
    time.sleep(0.5)

print("\n" + "="*60)
print("Monitoring for 10 seconds (touch the sensor)...")

start = time.time()
while time.time() - start < 10:
    if ser.in_waiting > 0:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line:
            print(f"  {line}")
    time.sleep(0.1)

ser.close()
print("\nDone!")
