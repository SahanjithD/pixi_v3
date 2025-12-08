#!/usr/bin/env python3
"""
Test ESP32 Expression Movements
Tests happy, scared, and confused expressions
"""

import serial
import time

PORT = '/dev/ttyACM0'
BAUD = 115200

print("="*60)
print("  ESP32 EXPRESSION MOVEMENTS TEST")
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
    
    print("\nTesting expression movements...")
    
    # Test 1: Happy
    print("\n1. HAPPY expression (wiggle forward/back)...")
    ser.write(b"HAPPY\n")
    ser.flush()
    time.sleep(1.5)
    
    # Test 2: Scared
    print("\n2. SCARED expression (back away)...")
    ser.write(b"SCARED\n")
    ser.flush()
    time.sleep(1.5)
    
    # Test 3: Confused
    print("\n3. CONFUSED expression (look left/right)...")
    ser.write(b"CONFUSED\n")
    ser.flush()
    time.sleep(2)
    
    # Test 4: Stop
    print("\n4. Stop...")
    ser.write(b"S\n")
    ser.flush()
    time.sleep(0.5)
    
    print("\n" + "="*60)
    print("✓ Expression test complete!")
    print("="*60)
    print("\nExpressions are now available in handlers:")
    print("  - handle_happy_dance() → HAPPY expression")
    print("  - handle_scared() → SCARED expression")
    print("  - handle_confused() → CONFUSED expression")
    
    ser.close()

except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
