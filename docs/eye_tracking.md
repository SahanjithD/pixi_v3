# Eye Tracking Integration for Pixi

## Overview
The eyes now automatically follow detected faces from the camera! The integration connects:
- **Face Detection** (from `pixi/perception/vision/face_detector.py`)
- **Eye Animation** (RoboEyes from `/test/moods/animation/new/updated/new/`)
- **Action System** (from `pixi/core/actions.py`)

## How It Works

### 1. Face Position → Eye Direction
When a face is detected, its position (normalized 0-1 coordinates) is mapped to eye gaze directions:

```
Screen Regions → Eye Directions:
NW  N  NE
W   C  E
SW  S  SE
```

The eyes will look in the direction where the face is detected.

### 2. Action-Based Reactions
Different actions trigger different eye moods and emoji reactions:

| Action | Eye Mood | Reactions |
|--------|----------|-----------|
| FOLLOW_PERSON | Curious | - |
| GREET_HAPPILY | Happy | ✨ Sparkle, ❤️ Heart |
| ENJOY_TOUCH | Happy | ❤️ Heart |
| SEARCH_FOR_HUMAN | Lonely/Sad | - |
| GO_TO_SLEEP | Sleepy/Tired | 💤 ZZZ |
| BACK_AWAY_SCARED | Scared | ❗ Exclamation |
| DO_A_HAPPY_DANCE | Excited/Happy | ⭐ Star, 🎵 Music |
| TILT_HEAD_CURIOUSLY | Curious | ❓ Question |

### 3. Real Emoji Reactions
Instead of custom drawn shapes, reactions now use **real emojis**:
- ❤️ Heart
- 👍 Thumbs Up
- ⭐ Star
- ✨ Sparkle
- 🔥 Fire
- 💤 ZZZ
- And more!

Emojis **pop out from the side of the eyes** (left or right) with smooth animations.

## Files Created

### Core Integration
- `pixi/drivers/eye_driver.py` - Main eye animation driver
- `pixi/drivers/eye_action_handlers.py` - Action handlers for eyes
- `pixi/runners/run_with_eyes.py` - Main runner with eye integration

### Testing
- `test_eye_tracking.py` - Simple test script for eye tracking

## Usage

### Run Pixi with Eye Tracking
```bash
cd /home/pixi/Documents/pixi_v2
python -m pixi.runners.run_with_eyes --preview
```

Options:
- `--preview` - Show camera preview window
- `--no-eyes` - Disable eye animations
- `--no-audio` - Disable audio features

### Test Eye Tracking Standalone
```bash
cd /home/pixi/Documents/pixi_v2
python test_eye_tracking.py
```

Keyboard controls during test:
- `q` - Quit
- `h` - Happy mood
- `t` - Tired mood
- `s` - Sad mood
- `a` - Angry mood
- `r` - Add heart reaction

## Eye Moods

The eyes support different moods that match Pixi's emotional state:

1. **DEFAULT** (Curious) - Normal rounded eyes
2. **HAPPY** - Eyes with curved bottom (smile)
3. **TIRED** - Half-closed horizontal eyelids
4. **SAD** - Drooping diagonal eyelids
5. **ANGRY** - Angled sharp eyelids
6. **SCARY** - Sharp V-shaped eyelids
7. **FROZEN** - Wide open, no eyelids

## Eye Behaviors

- **Face Tracking**: Eyes automatically look at detected faces
- **Idle Mode**: When no face detected, eyes look around randomly
- **Auto Blink**: Eyes blink naturally every 3-5 seconds
- **Curious Mode**: Eyes get slightly bigger when looking to the sides
- **Reactions**: Emoji reactions pop from the side and float upward

## Technical Details

### Coordinate Mapping
Face detection provides normalized coordinates (0-1):
- `center_x`: Horizontal position (0=left, 1=right)
- `center_y`: Vertical position (0=top, 1=bottom)

These are divided into a 3x3 grid to determine eye direction:
- Left third (< 0.33) → Look West
- Middle third (0.33-0.67) → Look Center
- Right third (> 0.67) → Look East

### Animation Performance
- Eyes update at **30 FPS**
- Face detection runs at **30 FPS**
- Smooth interpolation between positions
- Reaction animations are GPU-free (NumPy + PIL)

### Display Support
The eye driver auto-detects available displays:
- TFT displays via ST7789/ILI9341
- HDMI displays via framebuffer
- Falls back to headless mode if no display

## Troubleshooting

### Eyes not appearing
1. Check display connection
2. Verify RoboEyes files exist in `/test/moods/animation/new/updated/new/`
3. Run test script: `python test_eye_tracking.py`

### Eyes not tracking faces
1. Verify camera is working: `rpicam-vid -t 0 --preview`
2. Check face detection is working (use `--preview` flag)
3. Ensure adequate lighting for face detection

### Emoji not displaying
1. Install emoji font: `sudo apt-get install fonts-noto-color-emoji`
2. System will fall back to text symbols if font unavailable

## Future Enhancements

- [ ] Add more reaction types
- [ ] Pupil tracking within eyes
- [ ] Eye color changes based on mood
- [ ] Eyelid flutter for excitement
- [ ] Synchronized reactions (both eyes)
