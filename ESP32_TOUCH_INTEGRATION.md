# ESP32 Touch Sensor Integration Guide

## Overview
This guide shows how to integrate the ESP32 touch sensor with Pixi's eye animation system.

## Files Updated

### 1. `/home/pixi/Documents/pixi_v2/pixi/drivers/eye_action_handlers.py`
**Updated:** `handle_enjoy_touch()` function
- Sets eyes to HAPPY mood
- Enables curious flag on eyes object
- Triggers laugh animation
- Matches behavior from `test_touch_sensor.py`

```python
def handle_enjoy_touch(face_data: Optional[Dict] = None, **kwargs):
    """Happy eyes and laugh on touch (matches test_touch_sensor.py)"""
    eye_driver.set_mood("happy")
    
    if eye_driver.eyes and hasattr(eye_driver.eyes, "curious"):
        eye_driver.eyes.curious = True
    
    if eye_driver.eyes and hasattr(eye_driver.eyes, "laugh"):
        eye_driver.eyes.laugh()
    
    eye_driver.update()
```

### 2. `/home/pixi/Documents/pixi_v2/pixi/runners/run_realtime.py`
**Already correct:** `enjoy_touch_handler()` function
- Uses `state_manager.eyes` directly
- Sets HAPPY mood, curious flag, and calls laugh()

## ESP32 Setup

### Hardware Wiring
```
Touch Sensor → ESP32
-----------------------
Signal (OUT) → GPIO 5
VCC          → 3.3V
GND          → GND

ESP32 → Raspberry Pi
-----------------------
USB Data Cable → USB Port
```

### ESP32 Code (main.py)
Upload this to ESP32 using ampy:
```bash
cd /home/pixi/Documents/pixi_v2
source .venv/bin/activate
ampy --port /dev/ttyACM0 put esp32_test_heartbeat.py main.py
```

The code is already on your ESP32 in `main.py`:
```python
from machine import Pin
import time
import sys

touch = Pin(5, Pin.IN)

counter = 0

while True:
    # Send heartbeat every second
    if counter % 20 == 0:
        touch_state = touch.value()
        print(f"HEARTBEAT touch={touch_state}")
    
    # Check for touch
    if touch.value() == 1:
        print("TOUCH")
        time.sleep(0.3)
    
    counter += 1
    time.sleep(0.05)
```

## Integration with Full Pixi System

### Option 1: Add to run_with_eyes.py
Add ESP32 serial listener to the main loop:

```python
import serial

# In main() after eye_driver initialization:
esp32_ser = serial.Serial('/dev/ttyACM0', 115200, timeout=0.1)

# In main loop:
if esp32_ser.in_waiting > 0:
    line = esp32_ser.readline().decode('utf-8', errors='ignore').strip()
    if line == "TOUCH":
        # Trigger ENJOY_TOUCH action
        from pixi.core.actions import ActionName
        action = ACTION_REGISTRY.get_action(ActionName.ENJOY_TOUCH)
        if action:
            action.dispatch()
```

### Option 2: Create Touch Sensor Input Module
Create `/home/pixi/Documents/pixi_v2/pixi/perception/hardware/touch_sensor.py`:

```python
import serial
import threading
from typing import Callable

class TouchSensorMonitor:
    def __init__(self, port='/dev/ttyACM0', baud=115200, on_touch: Callable = None):
        self.port = port
        self.baud = baud
        self.on_touch = on_touch
        self.running = False
        self.thread = None
        
    def start(self):
        self.ser = serial.Serial(self.port, self.baud, timeout=0.1)
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        self.ser.close()
        
    def _monitor_loop(self):
        while self.running:
            if self.ser.in_waiting > 0:
                try:
                    line = self.ser.readline().decode('utf-8').strip()
                    if line == "TOUCH" and self.on_touch:
                        self.on_touch()
                except:
                    pass
```

Then use it in your runner:
```python
from pixi.perception.hardware.touch_sensor import TouchSensorMonitor

def on_touch_detected():
    action = ACTION_REGISTRY.get_action(ActionName.ENJOY_TOUCH)
    if action:
        action.dispatch()

touch_monitor = TouchSensorMonitor(on_touch=on_touch_detected)
touch_monitor.start()
```

## Testing

### Test Touch Sensor Only
```bash
cd /home/pixi/Documents/pixi_v2
source .venv/bin/activate
python test_touch_sensor.py
```

### Test with Full System
```bash
cd /home/pixi/Documents/pixi_v2
source .venv/bin/activate
python -m pixi.runners.run_with_eyes
```

## Troubleshooting

**ESP32 not detected:**
```bash
ls /dev/ttyACM* /dev/ttyUSB*
```
Update port in code if needed.

**No touch events:**
- Check wiring (GPIO 5, 3.3V, GND)
- Reset ESP32 (unplug/replug USB)
- Test with: `ampy --port /dev/ttyACM0 run esp32_test_heartbeat.py`

**Eyes don't react:**
- Verify action handler is registered
- Check that ENJOY_TOUCH action exists in ActionName enum
- Test standalone with `test_touch_sensor.py` first

## Files Reference

**Pi Side:**
- `test_touch_sensor.py` - Standalone test (working ✓)
- `pixi/drivers/eye_action_handlers.py` - Action handler (updated ✓)
- `pixi/drivers/eye_driver.py` - Eye control
- `pixi/runners/run_realtime.py` - Alternative handler (already correct ✓)

**ESP32 Side:**
- `main.py` - Touch sensor code (uploaded ✓)
- `esp32_test_heartbeat.py` - Source file

**Dependencies:**
- pyserial (already installed ✓)
- adafruit-ampy (for uploading to ESP32) ✓
