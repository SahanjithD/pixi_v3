"""
Raspberry Pi Motor Driver
Communicates with ESP32 via USB Serial to control motors
"""

import serial
import time
from typing import Optional


class ESP32MotorDriver:
    """Control robot motors via ESP32 over serial"""
    
    def __init__(self, port: str = '/dev/ttyACM0', baudrate: int = 115200, timeout: float = 0.1):
        """
        Initialize motor driver
        
        Args:
            port: Serial port for ESP32
            baudrate: Serial communication speed
            timeout: Serial read timeout
        """
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial = None
        self.connected = False
        
    def connect(self):
        """Connect to ESP32"""
        try:
            self.serial = serial.Serial(self.port, self.baudrate, timeout=self.timeout)
            time.sleep(0.5)  # Wait for ESP32 to initialize
            self.connected = True
            print(f"[Motors] Connected to ESP32 on {self.port}")
            return True
        except Exception as e:
            print(f"[Motors] Failed to connect: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """Disconnect from ESP32"""
        if self.serial:
            self.stop()  # Stop motors before disconnecting
            self.serial.close()
            self.connected = False
            print("[Motors] Disconnected from ESP32")
    
    def _send_command(self, command: str) -> bool:
        """
        Send command to ESP32 (fire and forget - no ACK needed)
        
        Args:
            command: Command string to send
            
        Returns:
            True if sent successfully
        """
        if not self.connected or not self.serial:
            return False
        
        try:
            # DEBUG: Print every command sent
            print(f"[Motors] CMD-> '{command}'")
            # Send simple single-letter command
            self.serial.write(f"{command}\n".encode())
            self.serial.flush()
            return True
            
        except Exception as e:
            print(f"[Motors] Send error: {e}")
            return False
    
    def forward(self, speed: int = 80, duration: Optional[float] = None):
        """
        Move forward
        
        Args:
            speed: Motor speed (0-100)
            duration: Optional duration in seconds, None for continuous
        """
        speed = max(0, min(100, speed))  # Clamp to 0-100
        success = self._send_command(f"F {speed}")
        
        if success and duration:
            time.sleep(duration)
            self.stop()
        
        return success
    
    def backward(self, speed: int = 80, duration: Optional[float] = None):
        """
        Move backward
        
        Args:
            speed: Motor speed (0-100)
            duration: Optional duration in seconds, None for continuous
        """
        speed = max(0, min(100, speed))
        success = self._send_command(f"B {speed}")
        
        if success and duration:
            time.sleep(duration)
            self.stop()
        
        return success
    
    def turn_left(self, speed: int = 80, duration: Optional[float] = None):
        """
        Turn left
        
        Args:
            speed: Turn speed (0-100)
            duration: Optional duration in seconds, None for continuous
        """
        speed = max(0, min(100, speed))
        success = self._send_command(f"L {speed}")
        
        if success and duration:
            time.sleep(duration)
            self.stop()
        
        return success
    
    def turn_right(self, speed: int = 80, duration: Optional[float] = None):
        """
        Turn right
        
        Args:
            speed: Turn speed (0-100)
            duration: Optional duration in seconds, None for continuous
        """
        speed = max(0, min(100, speed))
        success = self._send_command(f"R {speed}")
        
        if success and duration:
            time.sleep(duration)
            self.stop()
        
        return success
    
    def stop(self):
        """Stop all motors"""
        return self._send_command("S")
    
    def happy_expression(self):
        """Execute happy expression movement"""
        return self._send_command("HAPPY")
    
    def scared_expression(self):
        """Execute scared expression movement"""
        return self._send_command("SCARED")
    
    def confused_expression(self):
        """Execute confused expression movement"""
        return self._send_command("CONFUSED")
    
    def set_wheels(self, left_speed: float, right_speed: float):
        """
        Set individual wheel speeds (compatibility with existing code)
        
        Args:
            left_speed: Left wheel speed (-1.0 to 1.0)
            right_speed: Right wheel speed (-1.0 to 1.0)
        """
        # Convert -1.0 to 1.0 range to motor commands
        left_speed = max(-1.0, min(1.0, left_speed))
        right_speed = max(-1.0, min(1.0, right_speed))
        
        # Determine movement based on wheel speeds
        if abs(left_speed) < 0.05 and abs(right_speed) < 0.05:
            return self.stop()
        
        # Convert to 0-100 range
        left_pwm = int(abs(left_speed) * 100)
        right_pwm = int(abs(right_speed) * 100)
        avg_speed = (left_pwm + right_pwm) // 2
        
        # Determine direction
        if left_speed > 0 and right_speed > 0:
            # Both forward
            return self.forward(avg_speed)
        elif left_speed < 0 and right_speed < 0:
            # Both backward
            return self.backward(avg_speed)
        elif left_speed < 0 and right_speed > 0:
            # Turn right (left backward, right forward)
            return self.turn_right(avg_speed)
        elif left_speed > 0 and right_speed < 0:
            # Turn left (left forward, right backward)
            return self.turn_left(avg_speed)
        else:
            return self.stop()
    
    def check_touch_sensor(self) -> bool:
        """
        Check if touch sensor was triggered (non-blocking)
        
        Returns:
            True if TOUCH message received, False otherwise
        """
        if not self.connected or not self.serial:
            return False
        
        try:
            if self.serial.in_waiting > 0:
                line = self.serial.readline().decode('utf-8', errors='ignore').strip()
                return line == "TOUCH"
        except Exception:
            pass
        
        return False


# Singleton instance
_motor_driver = None


def get_motor_driver(port: str = '/dev/ttyACM0', baudrate: int = 115200) -> ESP32MotorDriver:
    """Get or create motor driver singleton"""
    global _motor_driver
    if _motor_driver is None:
        _motor_driver = ESP32MotorDriver(port=port, baudrate=baudrate)
    return _motor_driver
