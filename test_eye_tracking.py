# #!/usr/bin/env python3
# """
# Simple Eye Tracking Test
# Eyes smoothly follow detected faces - no reactions, just tracking
# """

# import time
# import sys
# from pathlib import Path
# import numpy as np

# # Add paths
# pixi_path = Path(__file__).resolve().parent
# sys.path.insert(0, str(pixi_path))
# test_path = Path.home() / "test" / "moods" / "animation" / "new" / "updated" / "new"
# sys.path.insert(0, str(test_path))

# print("[Test] Initializing display and face detection...")

# # Import display libraries
# import digitalio
# import board
# import busio
# import adafruit_rgb_display.ili9341 as ili9341
# from PIL import Image

# # Import eye animation
# from roboeyes_fast import FastRoboEyes, DEFAULT, N, NE, E, SE, S, SW, W, NW

# # Import face detection
# from pixi.perception.vision.face_detector import VisionProcessor

# # Initialize display
# print("[Test] Setting up TFT display...")
# rst = digitalio.DigitalInOut(board.D24)
# rst.direction = digitalio.Direction.OUTPUT
# rst.value = False
# time.sleep(0.1)
# rst.value = True
# time.sleep(0.1)

# spi = busio.SPI(clock=board.SCK, MOSI=board.MOSI, MISO=board.MISO)
# cs = digitalio.DigitalInOut(board.CE0)
# dc = digitalio.DigitalInOut(board.D25)
# led = digitalio.DigitalInOut(board.D18)
# led.direction = digitalio.Direction.OUTPUT
# led.value = False

# display = ili9341.ILI9341(
#     spi, cs=cs, dc=dc, rst=rst,
#     width=320, height=240,
#     rotation=0,
#     baudrate=64000000
# )

# WIDTH, HEIGHT = display.width, display.height
# display.fill(0x0000)
# time.sleep(0.1)
# led.value = True

# print(f"[Test] Display ready: {WIDTH}x{HEIGHT}")

# # Initialize eyes
# print("[Test] Setting up eyes...")
# eyes = FastRoboEyes(
#     display=None,
#     width=WIDTH,
#     height=HEIGHT,
#     frame_rate=60,
#     bgcolor=(0, 0, 0),
#     fgcolor=(173, 216, 230)  # Light blue
# )

# # Large, smooth eyes
# eyes.eyes_width(80, 80)
# eyes.eyes_height(80, 80)
# eyes.eyes_spacing(40)
# eyes.eyes_radius(15, 15)
# eyes.set_auto_blinker(True, interval=4, variation=2)
# eyes.curious = True  # Make eyes more expressive
# eyes.open()

# print("[Test] Eyes ready")

# # Initialize face detection
# print("[Test] Setting up camera and face detection...")

# # Initialize VisionProcessor
# vision = VisionProcessor(
#     camera_index=0,
#     frame_width=320,
#     frame_height=240,
#     min_face_confidence=0.5
# )
# print("[Test] VisionProcessor ready")

# # Use rpicam-vid for camera (avoids NumPy/libcamera conflicts)
# import subprocess
# print("[Test] Starting camera with rpicam-vid...")
# W, H = 640, 480
# FRAME_SIZE = int(W * H * 1.5)  # YUV420 format

# cam_cmd = [
#     "rpicam-vid",
#     "-t", "0",
#     "--inline",
#     "--nopreview", 
#     "--width", str(W),
#     "--height", str(H),
#     "--framerate", "30",
#     "--codec", "yuv420",
#     "-o", "-"
# ]

# cam_process = subprocess.Popen(cam_cmd, stdout=subprocess.PIPE, bufsize=2*FRAME_SIZE)

# print("[Test] Camera ready")
# print("\n" + "="*60)
# print("  EYE TRACKING TEST")
# print("="*60)
# print("\n  Move your face around - eyes will follow you!")
# print("  Press Ctrl+C to stop\n")

# def coords_to_direction(cx, cy):
#     """Convert normalized coordinates to eye direction"""
#     # Thresholds for smoother transitions
#     left_thresh = 0.35
#     right_thresh = 0.65
#     top_thresh = 0.35
#     bottom_thresh = 0.65
    
#     # Horizontal
#     if cx < left_thresh:
#         h_dir = "W"
#     elif cx > right_thresh:
#         h_dir = "E"
#     else:
#         h_dir = "C"
    
#     # Vertical
#     if cy < top_thresh:
#         v_dir = "N"
#     elif cy > bottom_thresh:
#         v_dir = "S"
#     else:
#         v_dir = "C"
    
#     direction_str = v_dir + h_dir
    
#     direction_map = {
#         "NC": N, "NE": NE, "EC": E, "SE": SE,
#         "SC": S, "SW": SW, "WC": W, "NW": NW,
#         "CC": 0
#     }
    
#     return direction_map.get(direction_str, 0)

# # Tracking state
# last_direction = 0
# no_face_timer = 0
# idle_mode_active = False

# # Frame timing
# frame_count = 0
# fps_start = time.time()
# last_display_update = time.time()
# display_interval = 1.0 / 30.0  # 30 FPS for display

# try:
#     while True:
#         now = time.time()
        
#         # Read YUV420 frame from rpicam-vid
#         raw_bytes = cam_process.stdout.read(FRAME_SIZE)
#         if len(raw_bytes) != FRAME_SIZE:
#             print("[Test] Camera stream ended")
#             break
        
#         # Convert YUV420 to BGR for VisionProcessor
#         yuv = np.frombuffer(raw_bytes, dtype=np.uint8).reshape((int(H * 1.5), W))
#         import cv2
#         frame_bgr = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420)
        
#         # Detect faces with VisionProcessor
#         face_detected = False
#         events = vision.process_frame(frame_bgr)
        
#         # Update State Manager
#         state_manager.tick()
        
#         if events:
#             # Get first face event
#             face_event = events[0]
#             face_data = face_event.data
            
#             # Update state with face info
#             state_manager.update_face_target(
#                 face_id="user",
#                 center_x=face_data["center_x"],
#                 center_y=face_data["center_y"],
#                 area=face_data["area"],
#                 confidence=face_data["confidence"]
#             )
            
#             # Calculate center (normalized 0-1)
#             cx = face_data["center_x"]
#             cy = face_data["center_y"]
            
#             # Map to eye direction
#             direction = coords_to_direction(cx, cy)
            
#             # Update eye position
#             if direction != last_direction:
#                 eyes.position = direction
#                 last_direction = direction
            
#             # Disable idle mode when tracking
#             if idle_mode_active:
#                 eyes.set_idle_mode(False)
#                 idle_mode_active = False
            
#             # Reset no-face timer
#             no_face_timer = now
#             face_detected = True
            
#         # Map Internal State to Eye Moods
#         current_state = state_manager.get_state()
#         pixi_mood = current_state["mood"]
        
#         target_mood = DEFAULT
#         if pixi_mood == "happy": target_mood = HAPPY
#         elif pixi_mood == "sleepy": target_mood = TIRED
#         elif pixi_mood == "scared": target_mood = FROZEN
#         elif pixi_mood == "alert": target_mood = FROZEN
#         elif pixi_mood == "lonely": target_mood = SAD
#         elif pixi_mood == "curious": target_mood = CURIOUS
#         elif pixi_mood == "excited": target_mood = HAPPY
#         elif pixi_mood == "playful": target_mood = HAPPY
        
#         if eyes.mood != target_mood:
#             eyes.mood = target_mood
            
#         # Print Status Line
#         status_line = f"\r[State] Mood: {pixi_mood.upper()} | Energy: {current_state['energy']:.2f} | Boredom: {current_state['boredom']:.2f}"
#         if face_detected:
#             status_line += f" | Face: ({cx:.2f}, {cy:.2f})"
#         else:
#             status_line += " | Searching..."
        
#         print(status_line + " " * 10, end="")
#         sys.stdout.flush()
        
#         if not face_detected:
#             # No face detected
#             if now - no_face_timer > 3.0 and not idle_mode_active:
#                 # After 3 seconds, start looking around
#                 eyes.set_idle_mode(True, interval=2, variation=2)
#                 idle_mode_active = True
        
#         # Update eye animation
#         eyes.update()
#         frame_count += 1
        
#         # Update display (throttled to 30 FPS)
#         if now - last_display_update >= display_interval:
#             display.image(eyes.get_image())
#             last_display_update = now
        
#         # Show FPS every 5 seconds
#         elapsed = now - fps_start
#         if elapsed >= 5.0:
#             fps = frame_count / elapsed
#             print(f"[FPS: {fps:.1f}] {'Tracking face' if face_detected else 'Searching...'}")
#             frame_count = 0
#             fps_start = now
        
#         # Small sleep for CPU
#         time.sleep(0.001)

# except KeyboardInterrupt:
#     print("\n[Test] Stopped by user")

# finally:
#     print("[Test] Cleaning up...")
#     if cam_process:
#         cam_process.terminate()
    
#     # Close eyes and clear display
#     eyes.close()
#     eyes.update()
#     display.image(eyes.get_image())
#     time.sleep(0.5)
    
#     # Turn off display
#     display.image(Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0)))
#     led.value = False
    
#     print("[Test] Done!")
