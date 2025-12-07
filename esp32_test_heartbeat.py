from machine import Pin
import time
import sys

# Heartbeat - send status every second
print("ESP32 Touch Sensor Starting...")

# Configure touch sensor on GPIO 5
touch = Pin(5, Pin.IN)

counter = 0

while True:
    # Send heartbeat every second
    if counter % 20 == 0:
        touch_state = touch.value()
        print(f"HEARTBEAT touch={touch_state}")
    
    # Also check for touch
    if touch.value() == 1:
        print("TOUCH")
        time.sleep(0.3)
    
    counter += 1
    time.sleep(0.05)
