"""
ESP32 Motor Control with Touch Sensor and Serial Communication
Upload this as main.py to ESP32

Pin Mapping:
- Motors: IN1=GPIO15, IN2=GPIO4, IN3=GPIO6, IN4=GPIO7
- Touch Sensor: GPIO5

Works with ESP32-S3 USB CDC
"""

from machine import Pin, PWM
import time
import sys
import select

# ==============================
# Motor Pin Setup
# ==============================
IN1 = PWM(Pin(15))   # Motor A IN1
IN2 = PWM(Pin(4))    # Motor A IN2
IN3 = PWM(Pin(6))    # Motor B IN3
IN4 = PWM(Pin(7))    # Motor B IN4

# Set PWM frequency
for pin in (IN1, IN2, IN3, IN4):
    pin.freq(1000)

# Touch sensor
touch_pin = Pin(5, Pin.IN)
last_touch_state = 0

# Serial input buffer
input_buffer = ""

# ==============================
# Motor Control Functions
# ==============================
def pwm_set(pin, speed):
    """Set PWM duty cycle (0-100%)"""
    duty = int((speed/100) * 65535)
    pin.duty_u16(duty)

def stop_all():
    """Stop all motors"""
    pwm_set(IN1, 0)
    pwm_set(IN2, 0)
    pwm_set(IN3, 0)
    pwm_set(IN4, 0)

def motorA_forward(speed=80):
    """Motor A (Right) forward"""
    pwm_set(IN1, 0)
    pwm_set(IN2, speed)

def motorA_backward(speed=80):
    """Motor A (Right) backward"""
    pwm_set(IN1, speed)
    pwm_set(IN2, 0)

def motorB_forward(speed=80):
    """Motor B (Left) forward"""
    pwm_set(IN3, 0)
    pwm_set(IN4, speed)

def motorB_backward(speed=80):
    """Motor B (Left) backward"""
    pwm_set(IN3, speed)
    pwm_set(IN4, 0)

def forward(speed=80):
    """Move forward"""
    motorA_forward(speed)
    motorB_forward(speed)

def backward(speed=80):
    """Move backward"""
    motorA_backward(speed)
    motorB_backward(speed)

def turn_right(speed=80):
    """Turn right (A backward, B forward)"""
    motorA_backward(speed)
    motorB_forward(speed)

def turn_left(speed=80):
    """Turn left (A forward, B backward)"""
    motorA_forward(speed)
    motorB_backward(speed)

# ==============================
# Command Parser
# ==============================
def execute_command(cmd):
    """Execute motor command from serial"""
    cmd = cmd.strip().upper()
    
    if cmd.startswith("FORWARD"):
        parts = cmd.split()
        speed = int(parts[1]) if len(parts) > 1 else 80
        forward(speed)
        print("OK:FORWARD")
        
    elif cmd.startswith("BACKWARD"):
        parts = cmd.split()
        speed = int(parts[1]) if len(parts) > 1 else 80
        backward(speed)
        print("OK:BACKWARD")
        
    elif cmd.startswith("LEFT"):
        parts = cmd.split()
        speed = int(parts[1]) if len(parts) > 1 else 80
        turn_left(speed)
        print("OK:LEFT")
        
    elif cmd.startswith("RIGHT"):
        parts = cmd.split()
        speed = int(parts[1]) if len(parts) > 1 else 80
        turn_right(speed)
        print("OK:RIGHT")
        
    elif cmd == "STOP":
        stop_all()
        print("OK:STOP")
        
    else:
        print("ERROR:UNKNOWN_COMMAND")

# ==============================
# Main Loop
# ==============================
print("ESP32 Motor Control Ready")
print("Commands: FORWARD [speed], BACKWARD [speed], LEFT [speed], RIGHT [speed], STOP")

# Create poll object for stdin
poll_obj = select.poll()
poll_obj.register(sys.stdin, select.POLLIN)

while True:
    # Check for touch sensor
    touch_state = touch_pin.value()
    if touch_state == 1 and last_touch_state == 0:
        print("TOUCH")
    last_touch_state = touch_state
    
    # Check for serial input
    events = poll_obj.poll(0)  # Non-blocking poll
    if events:
        char = sys.stdin.read(1)
        if char:
            if char in ('\n', '\r'):
                if input_buffer.strip():
                    execute_command(input_buffer.strip())
                input_buffer = ""
            else:
                input_buffer += char
    
    time.sleep(0.01)
