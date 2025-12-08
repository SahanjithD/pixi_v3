"""Hardware action handlers for Pixi robot."""

import time
from pixi.hardware.driver import HARDWARE
from pixi.display.roboeyes_fast import CURIOUS, SAD, HAPPY, DEFAULT, TIRED, SCARY






def handle_follow_person(face_data=None, gesture=None):
    """Follow detected person with eyes and movement."""
    if face_data:
        cx = face_data.get("center_x", 0.5)
        cy = face_data.get("center_y", 0.5)
        HARDWARE.look_at(cx, cy)

def handle_come_closer(face_data=None, gesture=None):
    """Move toward person."""
    HARDWARE.set_wheels(0.3, 0.3)
    time.sleep(0.5)
    HARDWARE.stop_motors()

def handle_happy_dance(face_data=None, gesture=None):
    """Perform happy dance animation - wiggle forward and back."""
    HARDWARE.set_face("happy")

    # Happy wiggle: forward-back movement
    HARDWARE.set_wheels(0.8, 0.8)  # Forward
    time.sleep(0.2)
    HARDWARE.stop_motors()
    time.sleep(0.2)
    
    HARDWARE.set_wheels(-0.8, -0.8)  # Backward
    time.sleep(0.2)
    HARDWARE.stop_motors()
    time.sleep(0.5)

def handle_scared(face_data=None, gesture=None):
    """Scared expression - back away quickly."""
    
    HARDWARE.set_face("scared")
    
    # Back away movement
    HARDWARE.set_wheels(-0.8, -0.8)  # Backward
    time.sleep(0.2)
    HARDWARE.stop_motors()
    time.sleep(0.2)
    
    HARDWARE.set_wheels(-0.8, -0.8)  # Backward again
    time.sleep(0.2)
    HARDWARE.stop_motors()
    time.sleep(0.5)

def handle_confused(face_data=None, gesture=None):
    """Confused expression - look left and right."""
    # Look right
    HARDWARE.set_wheels(0.8, -0.8)
    time.sleep(0.1)
    HARDWARE.stop_motors()
    time.sleep(0.2)
    
    # Look left
    HARDWARE.set_wheels(-0.8, 0.8)
    time.sleep(0.2)
    HARDWARE.stop_motors()
    time.sleep(0.2)
    
    # Look right
    HARDWARE.set_wheels(0.8, -0.8)
    time.sleep(0.2)
    HARDWARE.stop_motors()
    time.sleep(0.2)
    
    # Look left
    HARDWARE.set_wheels(-0.8, 0.8)
    time.sleep(0.1)
    HARDWARE.stop_motors()
    time.sleep(0.5)

def handle_look_around(face_data=None, gesture=None):
    """Scan environment by looking around with motors and eyes."""
    positions = [(0.2, 0.5), (0.8, 0.5), (0.5, 0.2), (0.5, 0.8), (0.5, 0.5)]
    for x, y in positions:
        HARDWARE.look_at(x, y)
        time.sleep(0.4)

def handle_stop(face_data=None, gesture=None):
    """Stop all motors and remain still."""
    HARDWARE.stop_motors()




def make_stub_handler(state_manager, action_enum, mood=None):
    """Generic handler: log and optionally set eye mood."""
    def handler(face_data=None, gesture=None):
        info = ""
        if face_data:
            info += f" [Target: x={face_data.get('center_x',0):.2f}]"
        current_state = state_manager.get_state()
        state_for_log = {k: v for k, v in current_state.items() if k not in ('last_action', 'recent_actions')}
        print(f"[Hardware] Executing: {action_enum.value}{info} [State: {state_for_log}]")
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
        state_for_log = {k: v for k, v in current_state.items() if k not in ('last_action', 'recent_actions')}
        print(f"[Hardware] Executing: ENJOY_TOUCH{info} [State: {state_for_log}]")
        
        # Access eyes object
        if hasattr(state_manager, 'eyes') and state_manager.eyes is not None:
            eyes = state_manager.eyes
            print(f"[Hardware] Setting eyes to HAPPY mood and laughing...")
            eyes.mood = HAPPY
            eyes.curious = True
            if hasattr(eyes, "laugh"):
                eyes.laugh()
                print(f"[Hardware] Laugh animation triggered!")
            else:
                print(f"[Hardware] WARNING: Eyes object has no 'laugh' method")
        else:
            print(f"[Hardware] WARNING: No eyes object found in state_manager")
    return handler


def make_look_around_handler(state_manager):
    """Eyes-only look around using FastRoboEyes idle mode."""
    def handler(face_data=None, gesture=None):
        info = ""
        if face_data:
            info += f" [Target: x={face_data.get('center_x',0):.2f}]"
        current_state = state_manager.get_state()
        state_for_log = {k: v for k, v in current_state.items() if k not in ('last_action', 'recent_actions')}
        print(f"[Hardware] Executing: LOOK_AROUND{info} [State: {state_for_log}]")

        if hasattr(state_manager, "eyes") and state_manager.eyes is not None:
            eyes = state_manager.eyes
            print("[Hardware] Setting eyes to idle look-around mode...")
            if hasattr(eyes, "set_idle_mode"):
                eyes.set_idle_mode(True, interval=2, variation=2)
            else:
                print("[Hardware] WARNING: Eyes object has no 'set_idle_mode' method")
        else:
            print("[Hardware] WARNING: No eyes object found in state_manager")

    return handler


def make_scared_handler(state_manager):
    """Handler for scared expression."""
    def handler(face_data=None, gesture=None):
        info = ""
        if face_data:
            info += f" [Target: x={face_data.get('center_x',0):.2f}]"
        current_state = state_manager.get_state()
        state_for_log = {k: v for k, v in current_state.items() if k not in ('last_action', 'recent_actions')}
        print(f"[Hardware] Executing: SCARED{info} [State: {state_for_log}] \n")

        if hasattr(state_manager, "eyes") and state_manager.eyes is not None:
            eyes = state_manager.eyes
            print("[Hardware] Setting eyes to SCARY mood...")
            eyes.mood = SCARY
        else:
            print("[Hardware] WARNING: No eyes object found in state_manager")
    
        # Back away movement
    HARDWARE.set_wheels(-0.8, -0.8)  # Backward
    time.sleep(0.2)
    HARDWARE.stop_motors()
    time.sleep(0.2)
    
    HARDWARE.set_wheels(-0.8, -0.8)  # Backward again
    time.sleep(0.2)
    HARDWARE.stop_motors()
    time.sleep(0.5)

    return handler


    