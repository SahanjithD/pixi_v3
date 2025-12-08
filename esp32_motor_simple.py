"""
ESP32 Motor Control - Simple Version
This version uses basic stdin polling that works reliably
Upload this as main.py to ESP32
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
    pin.duty_u16(int((speed/100) * 65535))

def stop_all():
    for pin in (IN1, IN2, IN3, IN4):
        pin.duty_u16(0)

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

# Command buffer
cmd_buf = ""

print("ESP32 Motor Control Ready")

while True:
    # Touch sensor
    t = touch_pin.value()
    if t == 1 and last_touch == 0:
        print("TOUCH")
    last_touch = t
    
    # Read commands
    while sys.stdin in sys.select.select([sys.stdin], [], [], 0)[0]:
        c = sys.stdin.read(1)
        if not c:
            break
        
        if c in ('\n', '\r'):
            if cmd_buf:
                cmd = cmd_buf.strip().upper()
                parts = cmd.split()
                
                if not parts:
                    cmd_buf = ""
                    continue
                
                action = parts[0]
                speed = int(parts[1]) if len(parts) > 1 else 80
                speed = max(0, min(100, speed))
                
                if action == "FORWARD":
                    forward(speed)
                    print("OK:FORWARD")
                elif action == "BACKWARD":
                    backward(speed)
                    print("OK:BACKWARD")
                elif action == "LEFT":
                    turn_left(speed)
                    print("OK:LEFT")
                elif action == "RIGHT":
                    turn_right(speed)
                    print("OK:RIGHT")
                elif action == "STOP":
                    stop_all()
                    print("OK:STOP")
                else:
                    print("ERROR:UNKNOWN")
                
                cmd_buf = ""
        else:
            cmd_buf += c
    
    time.sleep(0.01)
