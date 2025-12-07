#!/usr/bin/env python3
"""
Simple serial monitor to debug ESP32 connection
Tests multiple baud rates to find the correct one
"""

import serial
import time

ESP32_PORT = '/dev/ttyACM0'
BAUD_RATES = [9600, 19200, 38400, 57600, 115200]

print(f"Testing {ESP32_PORT} with different baud rates...")
print("Touch the sensor when prompted\n")

for baud in BAUD_RATES:
    print(f"\n{'='*60}")
    print(f"Testing {baud} baud...")
    print("="*60)
    
    try:
        ser = serial.Serial(ESP32_PORT, baud, timeout=0.5)
        time.sleep(1)
        
        # Clear buffer
        ser.reset_input_buffer()
        
        print("Listening for 3 seconds - touch the sensor now!")
        start = time.time()
        data_received = False
        
        while time.time() - start < 3:
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                data_received = True
                print(f"  Raw: {data}")
                try:
                    text = data.decode('utf-8').strip()
                    print(f"  Text: '{text}'")
                    if 'TOUCH' in text or 'ESP32' in text:
                        print(f"\n  ✓ SUCCESS! Correct baud rate is {baud}")
                        print(f"  Update your scripts to use: BAUD_RATE = {baud}")
                except Exception as e:
                    print(f"  Decode error: {e}")
            time.sleep(0.1)
        
        if not data_received:
            print("  No data received")
        
        ser.close()
        
    except Exception as e:
        print(f"  Error: {e}")

print("\n" + "="*60)
print("Test complete!")
print("="*60)
