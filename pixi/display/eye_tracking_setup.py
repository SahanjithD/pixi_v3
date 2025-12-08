import digitalio
import board
import busio
import adafruit_rgb_display.ili9341 as ili9341
from PIL import Image
from pixi.display.roboeyes_fast import (
    FastRoboEyes, DEFAULT, TIRED, ANGRY, HAPPY, CURIOUS, SAD, FROZEN, SCARY,
    N, NE, E, SE, S, SW, W, NW
)




def setup_eyes(width=320, height=240, baudrate=64000000):
    rst = digitalio.DigitalInOut(board.D24)
    rst.direction = digitalio.Direction.OUTPUT
    rst.value = False
    import time
    time.sleep(0.1)
    rst.value = True
    time.sleep(0.1)

    spi = busio.SPI(clock=board.SCK, MOSI=board.MOSI, MISO=board.MISO)
    cs = digitalio.DigitalInOut(board.CE0)
    dc = digitalio.DigitalInOut(board.D25)
    led = digitalio.DigitalInOut(board.D18)
    led.direction = digitalio.Direction.OUTPUT
    led.value = True

    display = ili9341.ILI9341(
        spi, cs=cs, dc=dc, rst=rst,
        width=width, height=height,
        rotation=0,
        baudrate=baudrate
    )
    display.fill(0x0000)
    time.sleep(0.1)

    eyes = FastRoboEyes(
        display=None,
        width=width,
        height=height,
        frame_rate=60,
        bgcolor=(0, 0, 0),
        fgcolor=(173, 216, 230)
    )
    eyes.eyes_width(80, 80)
    eyes.eyes_height(80, 80)
    eyes.eyes_spacing(40)
    eyes.eyes_radius(15, 15)
    eyes.set_auto_blinker(True, interval=4, variation=2)
    eyes.curious = True
    eyes.open()
    return eyes, display

def coords_to_direction(cx, cy):
    left_thresh = 0.35
    right_thresh = 0.65
    top_thresh = 0.35
    bottom_thresh = 0.65
    if cx < left_thresh:
        h_dir = "W"
    elif cx > right_thresh:
        h_dir = "E"
    else:
        h_dir = "C"
    if cy < top_thresh:
        v_dir = "N"
    elif cy > bottom_thresh:
        v_dir = "S"
    else:
        v_dir = "C"
    direction_str = v_dir + h_dir
    direction_map = {
        "NC": N, "NE": NE, "EC": E, "SE": SE,
        "SC": S, "SW": SW, "WC": W, "NW": NW,
        "CC": 0
    }
    return direction_map.get(direction_str, 0)


def make_stub_handler(state_manager, action_enum, mood=None):
    """Generic handler: log and optionally set eye mood."""
    def handler(face_data=None, gesture=None):
        info = ""
        if face_data:
            info += f" [Target: x={face_data.get('center_x',0):.2f}]"
        current_state = state_manager.get_state()
        print(f"[Hardware] Executing: {action_enum.value}{info} [State: {current_state}]")
        if mood is not None:
            state_manager.eyes.mood = mood
    return handler

def make_enjoy_touch_handler(state_manager):
    """Special handler for ENJOY_TOUCH (happy reaction)."""
    def handler(face_data=None, gesture=None):
        info = ""
        if face_data:
            info += f" [Target: x={face_data.get('center_x',0):.2f}]"
        current_state = state_manager.get_state()
        print(f"[Hardware] Executing: ENJOY_TOUCH{info} [State: {current_state}]")
        eyes = state_manager.eyes
        eyes.mood = HAPPY
        eyes.curious = True
        if hasattr(eyes, "laugh"):
            eyes.laugh()
    return handler