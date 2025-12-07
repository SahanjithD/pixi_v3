"""
ESP32 Touch Sensor - Main Loop
Upload this to ESP32 as main.py

Hardware:
- Touch sensor signal → GPIO 5
- Touch sensor VCC → 3.3V
- Touch sensor GND → GND
- ESP32 → USB to Raspberry Pi

Upload command:
ampy --port /dev/ttyACM0 put esp32_touch_main.py main.py
"""

from machine import Pin
import time
import sys

# Configure touch sensor on GPIO 5
touch_pin = Pin(5, Pin.IN)

def send_message(msg):
    """Send message via USB serial to Raspberry Pi"""
    print(msg)
    sys.stdout.flush()

# Send startup message
send_message("ESP32_TOUCH_READY")

# Track previous state to detect edges
last_state = 0
debounce_time = 0.05  # 50ms debounce

while True:
    current_state = touch_pin.value()
    
    # Detect rising edge (touch pressed)
    if current_state == 1 and last_state == 0:
        send_message("TOUCH")
        time.sleep(debounce_time)  # Debounce delay
    
    last_state = current_state
    time.sleep(0.01)  # Check every 10ms
