#!/usr/bin/env python3
"""
Simple eye animation test - no camera, just eyes on display
"""

import sys
from pathlib import Path
import time

# Add paths
pixi_path = Path(__file__).resolve().parent
sys.path.insert(0, str(pixi_path))

print("[Test] Importing eye driver...")
from pixi.drivers.eye_driver import EyeDriver

print("[Test] Initializing eyes...")
eye_driver = EyeDriver(display=None, width=320, height=240)

if not eye_driver.display:
    print("[Test] ERROR: Display not initialized!")
    sys.exit(1)

print("[Test] Display initialized successfully!")
print("[Test] Running animation for 30 seconds...")
print("[Test] Press Ctrl+C to stop")

try:
    start = time.time()
    frames = 0
    
    # Simulate some eye movements
    positions = [0, 3, 6, 5, 4, 1, 2, 3, 0]  # NE, E, SE, S, SW, W, NW, NE, Center
    position_idx = 0
    last_move = time.time()
    
    while time.time() - start < 30:
        # Change position every 2 seconds
        if time.time() - last_move > 2.0:
            from roboeyes_fast import N, NE, E, SE, S, SW, W, NW
            dirs = [0, N, NE, E, SE, S, SW, W, NW]
            eye_driver.eyes.position = dirs[positions[position_idx]]
            position_idx = (position_idx + 1) % len(positions)
            last_move = time.time()
            print(f"[Test] Looking direction {position_idx}")
        
        # Change mood every 5 seconds
        elapsed = time.time() - start
        if int(elapsed) % 5 == 0 and int(elapsed) > 0:
            moods = ["happy", "curious", "tired", "sad", "neutral"]
            mood = moods[int(elapsed // 5) % len(moods)]
            eye_driver.set_mood(mood)
        
        # Update and display
        eye_driver.update()
        frames += 1
        
        time.sleep(0.033)  # ~30 FPS
    
    elapsed = time.time() - start
    print(f"\n[Test] Completed: {frames} frames in {elapsed:.1f}s ({frames/elapsed:.1f} FPS)")
    
except KeyboardInterrupt:
    print("\n[Test] Stopped by user")

finally:
    # Clear display
    if eye_driver.display:
        from PIL import Image
        eye_driver.display.image(Image.new("RGB", (320, 240), (0, 0, 0)))
        if eye_driver.led:
            eye_driver.led.value = False
    print("[Test] Done!")
