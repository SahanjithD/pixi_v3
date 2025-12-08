# ESP32 Motor Control Integration

Complete motor control system for Pixi robot using ESP32.

## Hardware Setup

### ESP32 Pin Mapping
- **Motor A (Right)**: IN1=GPIO15, IN2=GPIO4
- **Motor B (Left)**: IN3=GPIO6, IN4=GPIO7
- **Touch Sensor**: GPIO5
- **Connection**: USB Serial (/dev/ttyACM0)

### Motor Driver
- L298N or similar dual H-bridge
- PWM frequency: 1000 Hz
- Speed range: 0-100%

## Software Architecture

### 1. ESP32 MicroPython (`esp32_motor_main.py`)
Runs on ESP32, handles:
- Motor PWM control
- Touch sensor monitoring
- Serial command parsing
- Response acknowledgments

**Commands:**
- `FORWARD [speed]` - Move forward (default speed: 80)
- `BACKWARD [speed]` - Move backward
- `LEFT [speed]` - Turn left
- `RIGHT [speed]` - Turn right
- `STOP` - Stop all motors

**Responses:**
- `OK:FORWARD`, `OK:BACKWARD`, etc. - Command acknowledged
- `ERROR:UNKNOWN_COMMAND` - Invalid command
- `TOUCH` - Touch sensor triggered

### 2. Raspberry Pi Motor Driver (`pixi/hardware/esp32_motor_driver.py`)
Python driver for Raspberry Pi, provides:
- Serial communication with ESP32
- High-level motor control API
- Touch sensor reading
- Compatibility with existing `HARDWARE.set_wheels()` interface

**API:**
```python
from pixi.hardware.esp32_motor_driver import get_motor_driver

motor = get_motor_driver('/dev/ttyACM0', 115200)
motor.connect()

# Direct commands
motor.forward(speed=80, duration=2.0)  # Optional duration
motor.backward(speed=60)
motor.turn_left(speed=70, duration=1.5)
motor.turn_right(speed=80)
motor.stop()

# Wheel-based (compatibility mode)
motor.set_wheels(left_speed=0.8, right_speed=0.8)  # -1.0 to 1.0

# Touch sensor
if motor.check_touch_sensor():
    print("Touch detected!")

motor.disconnect()
```

### 3. Integration with Pixi Brain (`run_realtime.py`)
Motor driver automatically integrated:
- `HARDWARE.attach_motor_driver(motor_driver)` - Connects motor driver
- `HARDWARE.set_wheels()` - Routes to ESP32 motor driver
- `HARDWARE.stop_motors()` - Emergency stop
- Touch sensor checked in main loop (Section A)

## Installation

### 1. Upload to ESP32
```bash
cd /home/pixi/Documents/pixi_v2
./upload_esp32_motors.sh
# Follow prompts, then power cycle ESP32
```

### 2. Test Motors
```bash
source .venv/bin/activate
python test_esp32_motors.py
```

### 3. Run Full System
```bash
source .venv/bin/activate
python -m pixi.runners.run_realtime --no-audio
```

## Motor Commands from Brain Actions

The brain can now trigger real motor movements:

| Brain Action | Motor Response |
|--------------|---------------|
| `FOLLOW_PERSON` | Turns toward detected face |
| `COME_CLOSER` | Moves forward toward person |
| `DO_A_HAPPY_DANCE` | Spin dance sequence |
| `LOOK_AROUND` | Scan left/right |
| `SEARCH_FOR_HUMAN` | Wander and look around |

## Troubleshooting

### ESP32 not responding
1. Check USB connection: `ls /dev/ttyACM*`
2. Verify code uploaded: `ampy -p /dev/ttyACM0 ls`
3. Power cycle ESP32 (unplug/replug USB)
4. Check serial monitor: `screen /dev/ttyACM0 115200`

### Motors not moving
1. Verify motor driver power supply
2. Check motor driver connections to ESP32 pins
3. Test with `test_esp32_motors.py`
4. Check for `OK:` responses in serial output

### Touch sensor not working
1. Verify GPIO5 connection
2. Test with `test_touch_sensor.py`
3. Check pull-up/pull-down resistor if needed

## Serial Protocol Details

### Command Format
```
<COMMAND> [SPEED]\n
```
- `COMMAND`: FORWARD, BACKWARD, LEFT, RIGHT, STOP
- `SPEED`: Optional integer 0-100 (default: 80)
- Line ending: `\n`

### Response Format
```
OK:<COMMAND>\n
ERROR:<MESSAGE>\n
TOUCH\n
```

### Example Session
```
RPI→ESP32: FORWARD 80\n
ESP32→RPI: OK:FORWARD\n

RPI→ESP32: STOP\n
ESP32→RPI: OK:STOP\n

ESP32→RPI: TOUCH\n  (when sensor triggered)
```

## Code Flow

```
Brain Decision (run_realtime.py)
    ↓
ACTION_REGISTRY.dispatch()
    ↓
Hardware Handler (hw_handlers.py)
    ↓
HARDWARE.set_wheels(left, right)
    ↓
ESP32MotorDriver.set_wheels()
    ↓
Serial: "FORWARD 80\n"
    ↓
ESP32 executes motor_forward()
    ↓
Serial: "OK:FORWARD\n"
```

## Future Enhancements

1. **WiFi Control**: Add WebSocket server to ESP32 for wireless control
2. **Encoder Feedback**: Add wheel encoders for precise movement
3. **IMU Integration**: Add gyroscope for accurate turns
4. **Battery Monitoring**: Report battery voltage via serial
5. **Multiple ESP32s**: Support separate ESP32 for motors and sensors

## Safety Features

- Automatic motor stop on disconnect
- Emergency stop in exception handler
- Timeout on command acknowledgment (500ms)
- Speed clamping (0-100%)
- Stop motors before cleanup
