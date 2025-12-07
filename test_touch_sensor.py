#!/usr/bin/env python3
"""
ESP32 Touch Sensor Test with Eye Animations
Connect ESP32 via USB and touch sensor on GPIO 5
"""

import serial
import time
import sys
from pathlib import Path

# Add paths
test_path = Path.home() / "test" / "moods" / "animation" / "new" / "updated" / "new"
sys.path.insert(0, str(test_path))

print("[Touch Test] Initializing display and eyes...")

# Import display libraries
import digitalio
import board
import busio
import adafruit_rgb_display.ili9341 as ili9341
from PIL import Image

# Import eye animation
from roboeyes_fast import FastRoboEyes, DEFAULT, HAPPY, CURIOUS

# Initialize display
print("[Touch Test] Setting up TFT display...")
rst = digitalio.DigitalInOut(board.D24)
rst.direction = digitalio.Direction.OUTPUT
rst.value = False
time.sleep(0.1)
rst.value = True
time.sleep(0.1)

spi = busio.SPI(clock=board.SCK, MOSI=board.MOSI, MISO=board.MISO)
cs = digitalio.DigitalInOut(board.CE0)
dc = digitalio.DigitalInOut(board.D25)
led = digitalio.DigitalInOut(board.D18)
led.direction = digitalio.Direction.OUTPUT
led.value = False

display = ili9341.ILI9341(
    spi, cs=cs, dc=dc, rst=rst,
    width=320, height=240,
    rotation=0,
    baudrate=64000000
)

WIDTH, HEIGHT = display.width, display.height
display.fill(0x0000)
time.sleep(0.1)
led.value = True

print(f"[Touch Test] Display ready: {WIDTH}x{HEIGHT}")

# Initialize eyes
print("[Touch Test] Setting up eyes...")
eyes = FastRoboEyes(
    display=None,
    width=WIDTH,
    height=HEIGHT,
    frame_rate=60,
    bgcolor=(0, 0, 0),
    fgcolor=(173, 216, 230)  # Light blue
)

# Large, smooth eyes
eyes.eyes_width(80, 80)
eyes.eyes_height(80, 80)
eyes.eyes_spacing(40)
eyes.eyes_radius(15, 15)
eyes.set_auto_blinker(True, interval=4, variation=2)
eyes.curious = True
eyes.open()

print("[Touch Test] Eyes ready")

# Connect to ESP32
ESP32_PORT = '/dev/ttyACM0'  # Change if needed
BAUD_RATE = 115200

print(f"[Touch Test] Connecting to ESP32 on {ESP32_PORT}...")

try:
    ser = serial.Serial(ESP32_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)  # Wait for ESP32 to initialize
    print("[Touch Test] ESP32 Connected!")
except Exception as e:
    print(f"[Touch Test] ERROR: Could not connect to ESP32: {e}")
    print("[Touch Test] Available ports:")
    import serial.tools.list_ports
    for port in serial.tools.list_ports.comports():
        print(f"  - {port.device}: {port.description}")
    led.value = False
    sys.exit(1)

print("\n" + "="*60)
print("  TOUCH SENSOR TEST")
print("="*60)
print("\n  Touch the sensor - eyes will react!")
print("  Press Ctrl+C to stop\n")

# State
touch_timer = 0
happy_duration = 2.0  # How long to stay happy after touch

# Frame timing
frame_count = 0
fps_start = time.time()
last_display_update = time.time()
display_interval = 1.0 / 30.0  # 30 FPS

try:
    while True:
        now = time.time()
        
        # Check for ESP32 messages
        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('utf-8').strip()
                
                if line == "TOUCH":
                    print(f"[Touch Test] Touch detected at {now:.2f}!")
                    
                    # Make eyes happy
                    eyes.mood = HAPPY
                    eyes.curious = True
                    eyes.laugh()
                    touch_timer = now
                    
            except UnicodeDecodeError:
                pass  # Ignore garbled data
        
        # Return to default after touch duration
        if touch_timer > 0 and now - touch_timer > happy_duration:
            eyes.mood = DEFAULT
            touch_timer = 0
        
        # Update eye animation
        eyes.update()
        frame_count += 1
        
        # Update display (throttled to 30 FPS)
        if now - last_display_update >= display_interval:
            display.image(eyes.get_image())
            last_display_update = now
        
        # Show FPS every 5 seconds
        elapsed = now - fps_start
        if elapsed >= 5.0:
            fps = frame_count / elapsed
            print(f"[FPS: {fps:.1f}] Waiting for touch...")
            frame_count = 0
            fps_start = now
        
        # Small sleep for CPU
        time.sleep(0.001)

except KeyboardInterrupt:
    print("\n[Touch Test] Stopped by user")

finally:
    print("[Touch Test] Cleaning up...")
    ser.close()
    
    # Close eyes and clear display
    eyes.close()
    eyes.update()
    display.image(eyes.get_image())
    time.sleep(0.5)
    
    # Turn off display
    display.image(Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0)))
    led.value = False
    
    print("[Touch Test] Done!")
