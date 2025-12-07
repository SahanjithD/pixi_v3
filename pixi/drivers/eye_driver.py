"""
Eye Animation Driver for Pixi
Integrates RoboEyes with the face detection system
"""

from __future__ import annotations
import time
from typing import Optional, Dict
from pathlib import Path
import sys

# Add the test directory to path to import roboeyes
test_path = Path.home() / "test" / "moods" / "animation" / "new" / "updated" / "new"
sys.path.insert(0, str(test_path))

try:
    from roboeyes_fast import FastRoboEyes, DEFAULT, TIRED, ANGRY, HAPPY, FROZEN, SCARY, SAD
    from roboeyes_fast import N, NE, E, SE, S, SW, W, NW
    from roboeyes_reactions import ReactionAnimator, ReactionType
    EYES_AVAILABLE = True
except ImportError as e:
    print(f"[EyeDriver] Warning: Could not import RoboEyes: {e}")
    EYES_AVAILABLE = False

try:
    import digitalio
    import board
    import busio
    import adafruit_rgb_display.ili9341 as ili9341
    from PIL import Image
    DISPLAY_AVAILABLE = True
except ImportError as e:
    print(f"[EyeDriver] Warning: Display hardware not available: {e}")
    DISPLAY_AVAILABLE = False


class EyeDriver:
    """
    Manages eye animations and tracks detected faces
    Translates face position to eye gaze direction
    """
    
    def __init__(self, display=None, width=320, height=240):
        self.width = width
        self.height = height
        self.eyes = None
        self.reactions = None
        self.last_update = time.time()
        self.current_mood = DEFAULT if EYES_AVAILABLE else None
        self.tracking_enabled = True
        self.display = None
        self.led = None
        
        if not EYES_AVAILABLE:
            print("[EyeDriver] Eyes disabled - RoboEyes not available")
            return
        
        # Initialize TFT display hardware
        if DISPLAY_AVAILABLE and display is None:
            try:
                print("[EyeDriver] Initializing TFT display...")
                
                # Reset display
                rst = digitalio.DigitalInOut(board.D24)
                rst.direction = digitalio.Direction.OUTPUT
                rst.value = False
                time.sleep(0.1)
                rst.value = True
                time.sleep(0.1)
                
                # Setup SPI
                spi = busio.SPI(clock=board.SCK, MOSI=board.MOSI, MISO=board.MISO)
                cs = digitalio.DigitalInOut(board.CE0)
                dc = digitalio.DigitalInOut(board.D25)
                
                # Backlight LED
                self.led = digitalio.DigitalInOut(board.D18)
                self.led.direction = digitalio.Direction.OUTPUT
                self.led.value = False
                
                # Initialize display
                self.display = ili9341.ILI9341(
                    spi, cs=cs, dc=dc, rst=rst,
                    width=width, height=height,
                    rotation=0,
                    baudrate=64000000
                )
                
                # Clear screen
                self.display.fill(0x0000)
                time.sleep(0.1)
                
                # Turn on backlight
                self.led.value = True
                
                print(f"[EyeDriver] Display initialized: {width}x{height}")
                
            except Exception as e:
                print(f"[EyeDriver] Failed to initialize display: {e}")
                self.display = None
        else:
            self.display = display
        
        # Initialize eyes
        self.eyes = FastRoboEyes(
            display=None,  # We'll handle display updates manually
            width=width,
            height=height,
            frame_rate=30,
            bgcolor=(0, 0, 0),
            fgcolor=(173, 216, 230)
        )
        
        # Initialize reactions
        self.reactions = ReactionAnimator(width, height)
        
        # Configure eyes
        self.eyes.eyes_width(80, 80)
        self.eyes.eyes_height(80, 80)
        self.eyes.eyes_spacing(40)
        self.eyes.eyes_radius(15, 15)
        self.eyes.set_auto_blinker(True, interval=3, variation=2)
        
        # Open eyes
        self.eyes.open()
        
        print("[EyeDriver] Eyes initialized and ready")
    
    def set_mood(self, mood_name: str):
        """Set eye mood based on Pixi's emotional state"""
        if not self.eyes:
            return
        
        mood_map = {
            "curious": DEFAULT,
            "happy": HAPPY,
            "playful": HAPPY,
            "alert": DEFAULT,
            "sleepy": TIRED,
            "scared": SCARY,
            "excited": HAPPY,
            "lonely": SAD,
            "neutral": DEFAULT,
            "angry": ANGRY
        }
        
        new_mood = mood_map.get(mood_name.lower(), DEFAULT)
        
        if new_mood != self.current_mood:
            self.current_mood = new_mood
            self.eyes.mood = new_mood
    
    def look_at_face(self, face_data: Dict[str, float]):
        """
        Make eyes look at detected face position
        face_data contains: center_x, center_y (normalized 0-1)
        """
        if not self.eyes or not self.tracking_enabled:
            return
        
        # Extract normalized position
        cx = face_data.get("center_x", 0.5)
        cy = face_data.get("center_y", 0.5)
        
        # Map normalized coordinates to eye direction
        # Divide screen into 9 regions (3x3 grid)
        direction = self._coords_to_direction(cx, cy)
        
        # Update eye position
        self.eyes.position = direction
        
        # Enable curious mode for more expressive eyes
        self.eyes.curious = True
    
    def _coords_to_direction(self, cx: float, cy: float) -> int:
        """
        Convert normalized coordinates (0-1) to direction constant
        Maps screen regions to eye directions:
        
        NW  N  NE
        W   C  E
        SW  S  SE
        """
        # Define thresholds for 3x3 grid
        left_thresh = 0.33
        right_thresh = 0.67
        top_thresh = 0.33
        bottom_thresh = 0.67
        
        # Determine horizontal direction
        if cx < left_thresh:
            h_dir = "W"
        elif cx > right_thresh:
            h_dir = "E"
        else:
            h_dir = "C"
        
        # Determine vertical direction
        if cy < top_thresh:
            v_dir = "N"
        elif cy > bottom_thresh:
            v_dir = "S"
        else:
            v_dir = "C"
        
        # Combine to get direction
        direction_str = v_dir + h_dir
        
        direction_map = {
            "NC": N,   # North Center
            "NE": NE,  # North East
            "EC": E,   # East Center
            "SE": SE,  # South East
            "SC": S,   # South Center
            "SW": SW,  # South West
            "WC": W,   # West Center
            "NW": NW,  # North West
            "CC": 0    # Center (default position)
        }
        
        return direction_map.get(direction_str, 0)
    
    def look_around(self):
        """Make eyes look around when no face detected"""
        if not self.eyes:
            return
        
        # Enable idle mode for automatic eye movement
        self.eyes.set_idle_mode(True, interval=2, variation=2)
    
    def stop_looking_around(self):
        """Stop idle eye movement"""
        if not self.eyes:
            return
        
        self.eyes.set_idle_mode(False)
    
    def add_reaction(self, reaction_type: str, side: str = "right"):
        """Add a reaction emoji animation"""
        if not self.reactions:
            return
        
        reaction_map = {
            "heart": ReactionType.HEART,
            "thumbs_up": ReactionType.THUMBS_UP,
            "thumbs_down": ReactionType.THUMBS_DOWN,
            "star": ReactionType.STAR,
            "sparkle": ReactionType.SPARKLE,
            "checkmark": ReactionType.CHECKMARK,
            "x_mark": ReactionType.X_MARK,
            "question": ReactionType.QUESTION,
            "exclamation": ReactionType.EXCLAMATION,
            "zzz": ReactionType.ZZZ,
            "music": ReactionType.MUSIC_NOTE,
            "lightbulb": ReactionType.LIGHTBULB,
            "fire": ReactionType.FIRE,
            "rainbow": ReactionType.RAINBOW
        }
        
        r_type = reaction_map.get(reaction_type.lower())
        if r_type:
            self.reactions.add_reaction(r_type, side=side)
    
    def blink(self):
        """Trigger a blink"""
        if self.eyes:
            self.eyes.blink()
    
    def wink(self, left: bool = False):
        """Wink one eye"""
        if self.eyes:
            if left:
                self.eyes.wink(left=True)
            else:
                self.eyes.wink(right=True)
    
    def update(self):
        """Update eye animation - call this every frame"""
        if not self.eyes:
            return
        
        now = time.time()
        
        # Update eyes
        self.eyes.update()
        
        # Update reactions
        if self.reactions:
            self.reactions.update()
            # Render reactions on eye buffer
            self.reactions.render(self.eyes.buffer)
        
        # Display to screen
        if self.display:
            self.display.image(self.eyes.get_image())
        
        self.last_update = now
    
    def close_eyes(self):
        """Close eyes (sleep mode)"""
        if self.eyes:
            self.eyes.close()
    
    def open_eyes(self):
        """Open eyes"""
        if self.eyes:
            self.eyes.open()
    
    def set_tracking_enabled(self, enabled: bool):
        """Enable/disable face tracking"""
        self.tracking_enabled = enabled
        if not enabled and self.eyes:
            self.eyes.curious = False
