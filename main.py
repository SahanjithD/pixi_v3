from machine import Pin
import time

touch_pin = Pin(5, Pin.IN)

print("ESP32_TOUCH_READY")

last_state = 0

while True:
    current_state = touch_pin.value()
    
    if current_state == 1 and last_state == 0:
        print("TOUCH")
        time.sleep(0.3)
    
    last_state = current_state
    time.sleep(0.01)
