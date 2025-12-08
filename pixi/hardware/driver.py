# File: pixi/hardware/driver.py
import time

class RobotHardware:
    def __init__(self):
        print("[HW] Initializing Robot Hardware...")
        self.current_speed = (0, 0)
        # Optional references to eyes/display so other modules can hook in
        self.eyes = None
        self.display = None
        self.motor_driver = None  # ESP32 motor driver

    def attach_motor_driver(self, motor_driver):
        """Attach ESP32 motor driver"""
        self.motor_driver = motor_driver
        print("[HW] Motor driver attached")

    def set_wheels(self, left: float, right: float):
        """Set wheel speeds (-1.0 to 1.0)"""
        self.current_speed = (left, right)
        if self.motor_driver:
            self.motor_driver.set_wheels(left, right)
        # print(f"[MOTORS] L={left:.2f} | R={right:.2f}") # Commented out to reduce noise

    def stop_motors(self):
        """Stop all motors"""
        if self.motor_driver:
            self.motor_driver.stop()
        self.set_wheels(0, 0)

    def set_face(self, expression_name: str):
        # Stub: Overridden by run_realtime.py
        pass

    def look_at(self, x: float, y: float):
        """
        Points eyes at a specific normalized coordinate.
        x, y: 0.0 to 1.0
        """
        # Stub: Overridden by run_realtime.py
        pass

    def play_audio(self, filename: str):
        print(f"[AUDIO] Playing: {filename}")

    # Optional: allow runner to attach eye control callbacks in one shot
    def attach_eyes(self, *, set_face_fn=None, look_at_fn=None, eyes=None, display=None):
        if set_face_fn:
            self.set_face = set_face_fn
        if look_at_fn:
            self.look_at = look_at_fn
        if eyes is not None:
            self.eyes = eyes
        if display is not None:
            self.display = display

    def render_eyes(self):
        """Push the current eye image to the display if attached."""
        if self.eyes is not None and self.display is not None:
            try:
                self.display.image(self.eyes.get_image())
            except Exception:
                pass

def make_face_adapter(eyes):
    """Creates a function to set eye expression/mood."""
    def set_face(expression_name: str):
        # Map expression names to eye moods if needed
        pass
    return set_face

def make_look_at_adapter(eyes):
    """Creates a function to point eyes at normalized coordinates."""
    def look_at(x: float, y: float):
        # Convert x,y to eye position/direction
        pass
    return look_at

HARDWARE = RobotHardware()