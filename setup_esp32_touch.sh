#!/bin/bash
# ESP32 Touch Sensor Setup Script
# Run this to upload code to ESP32

set -e  # Exit on error

echo "=================================="
echo "ESP32 Touch Sensor Setup"
echo "=================================="
echo

# Check if ESP32 is connected
if [ ! -e /dev/ttyACM0 ]; then
    echo "ERROR: ESP32 not found at /dev/ttyACM0"
    echo "Available ports:"
    ls /dev/tty* 2>/dev/null | grep -E "(ACM|USB)" || echo "  None found"
    exit 1
fi

echo "✓ ESP32 found at /dev/ttyACM0"
echo

# Activate virtual environment
cd /home/pixi/Documents/pixi_v2
source .venv/bin/activate

# Check if ampy is installed
if ! command -v ampy &> /dev/null; then
    echo "Installing ampy..."
    pip install adafruit-ampy
fi

echo "✓ ampy ready"
echo

# Menu
echo "Select an option:"
echo "  1) Test touch sensor (run debug test)"
echo "  2) Upload main.py (for production use)"
echo "  3) List files on ESP32"
echo "  4) Read current main.py from ESP32"
echo
read -p "Enter choice [1-4]: " choice

case $choice in
    1)
        echo
        echo "Running touch sensor test..."
        echo "Press Ctrl+C to stop"
        echo
        ampy --port /dev/ttyACM0 run esp32_touch_test.py
        ;;
    2)
        echo
        echo "Uploading main.py to ESP32..."
        ampy --port /dev/ttyACM0 put esp32_touch_main.py main.py
        echo "✓ Upload complete!"
        echo
        echo "Reset ESP32 (unplug/replug USB) to start the new code"
        ;;
    3)
        echo
        echo "Files on ESP32:"
        ampy --port /dev/ttyACM0 ls
        ;;
    4)
        echo
        echo "Current main.py on ESP32:"
        echo "------------------------"
        ampy --port /dev/ttyACM0 get main.py
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo
echo "Done!"
