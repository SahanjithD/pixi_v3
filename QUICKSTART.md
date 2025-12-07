# Pixi Eye Tracking - Quick Start Guide

## ✅ Setup Complete!

You now have **ONE unified environment** (`pixi_v2/.venv`) with all dependencies:
- Brain/AI (LangChain, OpenAI)
- Vision (MediaPipe, OpenCV, face detection)
- Display (Adafruit RGB Display, PIL)
- Audio (Vosk, Porcupine)
- Hardware (RPi.GPIO, Blinka)

## 🚀 How to Run

### Option 1: Easy Start (Interactive Menu)
```bash
cd ~/Documents/pixi_v2
./start_pixi.sh
```

Then choose:
1. **Eyes only** - Test display animation (no camera)
2. **Full system** - Everything (eyes + face tracking + voice)
3. **Eyes + Face** - Eyes track faces (no voice)

### Option 2: Direct Commands

**Test eyes only (no camera):**
```bash
cd ~/Documents/pixi_v2
source .venv/bin/activate
python test_eyes_only.py
```

**Full system with everything:**
```bash
cd ~/Documents/pixi_v2
source .venv/bin/activate
python -m pixi.runners.run_with_eyes
```

**Eyes tracking faces (no audio):**
```bash
cd ~/Documents/pixi_v2
source .venv/bin/activate
python -m pixi.runners.run_with_eyes --no-audio
```

## 🐛 Troubleshooting

### "GPIO busy" error
```bash
# Kill all Python processes
sudo pkill -f python

# Wait a moment
sleep 2

# Try again
cd ~/Documents/pixi_v2
./start_pixi.sh
```

### Still not working?
Reboot to clear all GPIO locks:
```bash
sudo reboot
```

After reboot:
```bash
cd ~/Documents/pixi_v2
./start_pixi.sh
```

### No display output?
Check connections:
- TFT display connected to SPI pins
- Backlight LED on GPIO 18
- DC on GPIO 25, CS on CE0, RST on GPIO 24

## 📝 What's Happening

When running, Pixi will:
1. ✅ Initialize TFT display (320x240)
2. 👁️ Show animated eyes
3. 📷 Detect faces from camera
4. 🎯 Track faces with eye movement
5. 😊 Show moods (happy, sad, tired, etc.)
6. 💖 Display emoji reactions
7. 🧠 Make decisions based on emotional state

## 🎮 Eye Features

- **Face Tracking**: Eyes follow detected faces in 9 directions
- **Moods**: Happy, Sad, Tired, Angry, Scared, Curious, Frozen
- **Reactions**: Real emojis (❤️ 👍 ⭐ 🔥 ✨) pop from eyes
- **Auto Blink**: Natural blinking every 3-5 seconds
- **Idle Mode**: Eyes look around when no face detected

## 📁 Key Files

- `start_pixi.sh` - Main startup script
- `test_eyes_only.py` - Test display without camera
- `test_eye_tracking.py` - Test with camera preview
- `pixi/runners/run_with_eyes.py` - Full system runner
- `pixi/drivers/eye_driver.py` - Eye animation driver
- `requirements_full.txt` - All dependencies

## 🔧 Advanced

**Install new packages:**
```bash
cd ~/Documents/pixi_v2
source .venv/bin/activate
pip install <package-name>
```

**Update requirements:**
```bash
pip freeze > requirements_full.txt
```

**Check what's installed:**
```bash
pip list
```
