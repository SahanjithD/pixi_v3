#!/bin/bash
# Startup script for Pixi with eye tracking
# Run this script to start the complete system

echo "🤖 Starting Pixi Eye Tracking System..."

# Navigate to project directory
cd /home/pixi/Documents/pixi_v2

# Activate virtual environment
source .venv/bin/activate

# Check if GPIO is available
if [ ! -w /dev/gpiomem ]; then
    echo "⚠️  Warning: No GPIO access. You may need to add user to gpio group:"
    echo "   sudo usermod -a -G gpio $USER"
    echo "   Then log out and back in."
fi

# Kill any existing Python processes using GPIO
echo "🧹 Cleaning up existing processes..."
sudo pkill -f "python.*test_eyes" 2>/dev/null
sudo pkill -f "python.*example3" 2>/dev/null
sleep 1

# Choose mode
echo ""
echo "Select mode:"
echo "  1) Eyes only (test display)"
echo "  2) Full system (eyes + face tracking + brain)"
echo "  3) Eyes with face tracking (no audio)"
read -p "Enter choice [1-3]: " choice

case $choice in
    1)
        echo "🎨 Starting eyes-only test..."
        python test_eyes_only.py
        ;;
    2)
        echo "🧠 Starting full Pixi system..."
        python -m pixi.runners.run_with_eyes
        ;;
    3)
        echo "👁️ Starting eyes with face tracking..."
        python -m pixi.runners.run_with_eyes --no-audio
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

# Cleanup on exit
echo ""
echo "✅ Pixi stopped. Cleaning up..."
