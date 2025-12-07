"""
ESP32 Touch Sensor Test - Debug Version
Upload this to test if touch sensor is working

Shows:
- Continuous heartbeat every second
- Touch state (0 or 1)
- TOUCH event when pressed

Upload command:
ampy --port /dev/ttyACM0 run esp32_touch_test.py
"""

from machine import Pin
import time

# Configure touch sensor on GPIO 5
touch_pin = Pin(5, Pin.IN)

print("="*50)
print("ESP32 TOUCH SENSOR TEST")
print("="*50)
print("GPIO 5 configured as INPUT")
print("Touch the sensor to test...")
print()

counter = 0
last_state = 0

while True:
    current_state = touch_pin.value()
    
    # Print heartbeat every second (20 loops x 50ms = 1000ms)
    if counter % 20 == 0:
        print(f"[Heartbeat] Touch State: {current_state}")
    
    # Detect state change
    if current_state == 1 and last_state == 0:
        print(">>> TOUCH DETECTED! <<<")
    elif current_state == 0 and last_state == 1:
        print(">>> TOUCH RELEASED <<<")
    
    last_state = current_state
    counter += 1
    time.sleep(0.05)
