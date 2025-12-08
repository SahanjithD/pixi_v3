#!/usr/bin/env python3
"""
Simple Motor Test - Uses single letter commands
"""

import serial
import time

PORT = '/dev/ttyACM0'
BAUD = 115200

print("="*60)
print("  ESP32 MOTOR TEST (Simple Commands)")
print("="*60)
print()
print("After power cycling ESP32, press Enter...")
input()

try:
    ser = serial.Serial(PORT, BAUD, timeout=0.5)
    print(f"✓ Connected to {PORT}")
    time.sleep(2)
    
    # Clear startup messages
    while ser.in_waiting > 0:
        print(f"[Startup] {ser.readline().decode('utf-8', errors='ignore').strip()}")
    
    print("\nTesting motors...")
    
    # Test 1: Forward
    print("\n1. Forward...")
    ser.write(b"F\n")
    time.sleep(0.2)
    while ser.in_waiting > 0:
        print(f"   {ser.readline().decode('utf-8', errors='ignore').strip()}")
    time.sleep(2)
    
    # Stop
    print("   Stop...")
    ser.write(b"S\n")
    time.sleep(0.2)
    while ser.in_waiting > 0:
        print(f"   {ser.readline().decode('utf-8', errors='ignore').strip()}")
    time.sleep(1)
    
    # Test 2: Backward
    print("\n2. Backward...")
    ser.write(b"B\n")
    time.sleep(0.2)
    while ser.in_waiting > 0:
        print(f"   {ser.readline().decode('utf-8', errors='ignore').strip()}")
    time.sleep(2)
    
    ser.write(b"S\n")
    time.sleep(0.2)
    while ser.in_waiting > 0:
        ser.readline()
    time.sleep(1)
    
    # Test 3: Left
    print("\n3. Turn Left...")
    ser.write(b"L\n")
    time.sleep(0.2)
    while ser.in_waiting > 0:
        print(f"   {ser.readline().decode('utf-8', errors='ignore').strip()}")
    time.sleep(1.5)
    
    ser.write(b"S\n")
    time.sleep(0.2)
    while ser.in_waiting > 0:
        ser.readline()
    time.sleep(1)
    
    # Test 4: Right
    print("\n4. Turn Right...")
    ser.write(b"R\n")
    time.sleep(0.2)
    while ser.in_waiting > 0:
        print(f"   {ser.readline().decode('utf-8', errors='ignore').strip()}")
    time.sleep(1.5)
    
    ser.write(b"S\n")
    time.sleep(0.2)
    while ser.in_waiting > 0:
        ser.readline()
    
    print("\n5. Monitoring touch sensor (5 seconds)...")
    print("   Touch the sensor now!")
    start = time.time()
    while time.time() - start < 5:
        if ser.in_waiting > 0:
            msg = ser.readline().decode('utf-8', errors='ignore').strip()
            if msg == "TOUCH":
                print("   👆 TOUCH detected!")
        time.sleep(0.05)
    
    print("\n" + "="*60)
    print("✓ Motor test complete!")
    print("="*60)
    
    ser.close()

except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
