from machine import Pin
import time
import sys

# Configure touch sensor on GPIO 5
touch = Pin(5, Pin.IN)

def send(msg):
    """Send message via serial"""
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()

# Send startup message
send("ESP32_READY")

last_state = 0

while True:
    current_state = touch.value()
    
    # Detect rising edge (touch detected)
    if current_state == 1 and last_state == 0:
        send("TOUCH")
    
    last_state = current_state
    time.sleep(0.05)  # Check every 50ms
