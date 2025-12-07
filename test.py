from machine import Pin
import time

touch_pin = Pin(5, Pin.IN)

print("ESP32 TOUCH TEST - GPIO 5")
print("Touch sensor to test...")

counter = 0
last_state = 0

while True:
    current_state = touch_pin.value()
    
    if counter % 20 == 0:
        print(f"Heartbeat: State={current_state}")
    
    if current_state == 1 and last_state == 0:
        print("TOUCH!")
    
    last_state = current_state
    counter += 1
    time.sleep(0.05)
