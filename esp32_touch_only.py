"""
ESP32 Touch + Motor Control - No sys.select version
Upload this as main.py to ESP32
Works without sys.select for better compatibility
"""

from machine import Pin, PWM
import time
import sys

# Motor pins
IN1 = PWM(Pin(15), freq=1000)
IN2 = PWM(Pin(4), freq=1000)
IN3 = PWM(Pin(6), freq=1000)
IN4 = PWM(Pin(7), freq=1000)

# Touch sensor
touch_pin = Pin(5, Pin.IN)
last_touch = 0

def pwm_set(pin, speed):
    duty = int((speed/100) * 65535)
    pin.duty_u16(duty)

def stop_all():
    pwm_set(IN1, 0)
    pwm_set(IN2, 0)
    pwm_set(IN3, 0)
    pwm_set(IN4, 0)

def forward(speed=80):
    pwm_set(IN1, 0)
    pwm_set(IN2, speed)
    pwm_set(IN3, 0)
    pwm_set(IN4, speed)

def backward(speed=80):
    pwm_set(IN1, speed)
    pwm_set(IN2, 0)
    pwm_set(IN3, speed)
    pwm_set(IN4, 0)

def turn_left(speed=80):
    pwm_set(IN1, 0)
    pwm_set(IN2, speed)
    pwm_set(IN3, speed)
    pwm_set(IN4, 0)

def turn_right(speed=80):
    pwm_set(IN1, speed)
    pwm_set(IN2, 0)
    pwm_set(IN3, 0)
    pwm_set(IN4, speed)

# Expression actions
def happy():
    """Happy expression - wiggle forward/back"""
    forward(80)
    time.sleep(0.2)
    stop_all()
    time.sleep(0.2)
    backward(80)
    time.sleep(0.2)
    stop_all()

def scared():
    """Scared expression - back away quickly"""
    backward(80)
    time.sleep(0.2)
    stop_all()
    time.sleep(0.2)
    backward(80)
    time.sleep(0.2)
    stop_all()

def confused():
    """Confused expression - look left/right"""
    turn_right(80)
    time.sleep(0.1)
    stop_all()
    time.sleep(0.2)
    turn_left(80)
    time.sleep(0.2)
    stop_all()
    time.sleep(0.2)
    turn_right(80)
    time.sleep(0.2)
    stop_all()
    time.sleep(0.2)
    turn_left(80)
    time.sleep(0.1)
    stop_all()

# Buffer for commands
buffer = []

print("ESP32 Ready")

while True:
    # Touch sensor check
    t = touch_pin.value()
    if t == 1 and last_touch == 0:
        print("TOUCH")
    last_touch = t
    
    # Non-blocking serial read - collect characters
    while True:
        try:
            # Check if char available (this works on ESP32-S3 USB CDC)
            if hasattr(sys.stdin, 'read'):
                # Try to read without blocking
                import select
                ready = select.select([sys.stdin], [], [], 0)
                if ready[0]:
                    c = sys.stdin.read(1)
                    if not c:
                        break
                    
                    if c == '\n' or c == '\r':
                        if buffer:
                            cmd = ''.join(buffer).strip()
                            buffer = []
                            
                            # Parse command
                            parts = cmd.split()
                            if parts:
                                action = parts[0].upper()
                                speed = 80
                                if len(parts) > 1:
                                    try:
                                        speed = int(parts[1])
                                    except:
                                        pass
                                
                                # Execute
                                if action == 'F':
                                    forward(speed)
                                elif action == 'B':
                                    backward(speed)
                                elif action == 'L':
                                    turn_left(speed)
                                elif action == 'R':
                                    turn_right(speed)
                                elif action == 'S':
                                    stop_all()
                                elif action == 'HAPPY':
                                    happy()
                                elif action == 'SCARED':
                                    scared()
                                elif action == 'CONFUSED':
                                    confused()
                    else:
                        buffer.append(c)
                else:
                    break
            else:
                break
        except:
            # If select fails, just continue
            break
    
    time.sleep(0.01)
