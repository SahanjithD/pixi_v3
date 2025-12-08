#!/bin/bash
# Upload ESP32 motor control code to ESP32

echo "========================================"
echo "  ESP32 Motor Control Upload Script"
echo "========================================"
echo ""
echo "This will upload motor control code to ESP32"
echo ""

# Check if ampy is installed
if ! command -v ampy &> /dev/null; then
    echo "ERROR: ampy not found"
    echo "Install with: pip install adafruit-ampy"
    exit 1
fi

# Ask for port
read -p "Enter ESP32 port [/dev/ttyACM0]: " PORT
PORT=${PORT:-/dev/ttyACM0}

# Check if port exists
if [ ! -e "$PORT" ]; then
    echo "ERROR: Port $PORT does not exist"
    echo "Available ports:"
    ls /dev/ttyACM* /dev/ttyUSB* 2>/dev/null || echo "  No USB serial devices found"
    exit 1
fi

echo ""
echo "Uploading to $PORT..."
echo ""

# Upload main.py
echo "1. Uploading main.py..."
if ampy -p "$PORT" put esp32_motor_main.py main.py; then
    echo "   ✓ main.py uploaded"
else
    echo "   ✗ Upload failed"
    exit 1
fi

echo ""
echo "========================================"
echo "  Upload Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Unplug and replug ESP32 USB cable"
echo "  2. Run: python test_esp32_motors.py"
echo ""
echo "Motor Pin Mapping:"
echo "  IN1 (Motor A) = GPIO 15"
echo "  IN2 (Motor A) = GPIO 4"
echo "  IN3 (Motor B) = GPIO 6"
echo "  IN4 (Motor B) = GPIO 7"
echo "  Touch Sensor  = GPIO 5"
echo ""
