from __future__ import annotations

import argparse
import time
import cv2
import sys
import subprocess
import threading
import numpy as np
import serial
from pathlib import Path
from pixi.display.eye_tracking_setup import setup_eyes as et_setup_eyes, coords_to_direction
from pixi.display.roboeyes_fast import CURIOUS, SAD

# --- HARDWARE IMPORTS ---
import digitalio
import board
import busio
import adafruit_rgb_display.ili9341 as ili9341

# Try to import the specific constants from your version of roboeyes
try:
    from pixi.display.roboeyes_fast import FastRoboEyes, DEFAULT, HAPPY, ANGRY, TIRED
except ImportError:
    # Fallback if imports are slightly different
    from pixi.display.roboeyes_fast import FastRoboEyes
    DEFAULT, HAPPY, ANGRY, TIRED = 0, 3, 2, 1

# --- DRIVER & HANDLER IMPORTS ---
from pixi.hardware.driver import HARDWARE
import pixi.hardware.handlers as hw_handlers

# --- CORE IMPORTS ---
from pixi.core.state_manager import StateManager
from pixi.core.local_brain import LocalBrain
from pixi.core.reasoning_engine import ReasoningEngine
from pixi.core.actions import ACTION_REGISTRY, ActionName
from pixi.perception.audio.hotword import HotwordDetector
from pixi.perception.audio.speech import SpeechRecorder, SpeechCaptureConfig, VoskSpeechRecognizer

def render_loop(eyes, display, stop_event):
    """
    Dedicated thread for smooth eye animation (60 FPS).
    Decouples rendering from the slower main logic loop.
    """
    print("[Display] Starting Render Thread...")
    last_update = 0
    INTERVAL = 1.0 / 60.0 # Target 60 FPS
    
    while not stop_event.is_set():
        now = time.time()
        if now - last_update >= INTERVAL:
            try:
                eyes.update()
                img = eyes.get_image()
                display.image(img)
                last_update = now
            except Exception as e:
                print(f"[Display] Render Error: {e}")
        else:
            time.sleep(0.001) # Yield CPU
    print("[Display] Stopping Render Thread...")

def setup_display():
    """Initializes display and eyes using the shared eye-tracking helper."""
    try:
        eyes, display = et_setup_eyes(width=320, height=240, baudrate=64000000)

        # 4. INJECT HARDWARE ADAPTER
        def _real_face_adapter(expression_name: str):
            expression_name = expression_name.lower()
            
            if expression_name in ["happy", "excited", "love", "love_eyes", "puppy_eyes"]:
                eyes.mood = HAPPY
                if "eyes" in expression_name: 
                    eyes.blink()
            
            elif expression_name in ["angry"]:
                eyes.mood = ANGRY
            
            elif expression_name in ["tired", "confused", "scared"]:
                eyes.mood = TIRED
            
            else:
                eyes.mood = DEFAULT

        HARDWARE.attach_eyes(set_face_fn=_real_face_adapter, eyes=eyes, display=display)
        print("[Pixi] Hardware Driver linked to LCD Eyes.")

        return eyes, display
        
    except Exception as e:
        print(f"[Hardware] Display Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def attach_real_handlers(state_manager: StateManager):
    """Wires ActionNames to actual Eye Movements and logs State."""
    
    def _stub_handler(action_enum, mood=None):
        def handler(face_data=None, gesture=None):
            info = ""
            if face_data:
                info += f" [Target: x={face_data.get('center_x',0):.2f}]"
            current_state = state_manager.get_state()
            print(f"[Hardware] Executing: {action_enum.value}{info} [State: {current_state}]")
            if mood is not None and hasattr(state_manager, 'eyes'):
                state_manager.eyes.mood = mood
        return handler

    def enjoy_touch_handler(face_data=None, gesture=None):
        # Mimic test_touch_sensor.py happy reaction
        info = ""
        if face_data:
            info += f" [Target: x={face_data.get('center_x',0):.2f}]"
        current_state = state_manager.get_state()
        print(f"[Hardware] Executing: ENJOY_TOUCH{info} [State: {current_state}]")
        if hasattr(state_manager, 'eyes'):
            eyes = state_manager.eyes
            eyes.mood = HAPPY
            eyes.curious = True
            if hasattr(eyes, 'laugh'):
                eyes.laugh()

    # Wire all actions to stubs with appropriate moods
    ACTION_REGISTRY.attach_handler(ActionName.FOLLOW_PERSON, _stub_handler(ActionName.FOLLOW_PERSON, mood=CURIOUS))
    ACTION_REGISTRY.attach_handler(ActionName.COME_CLOSER, _stub_handler(ActionName.COME_CLOSER, mood=CURIOUS))
    ACTION_REGISTRY.attach_handler(ActionName.ENJOY_TOUCH, enjoy_touch_handler)
    ACTION_REGISTRY.attach_handler(ActionName.DO_A_HAPPY_DANCE, _stub_handler(ActionName.DO_A_HAPPY_DANCE, mood=HAPPY))
    ACTION_REGISTRY.attach_handler(ActionName.GREET_HAPPILY, _stub_handler(ActionName.GREET_HAPPILY, mood=HAPPY))
    ACTION_REGISTRY.attach_handler(ActionName.LOOK_AROUND, _stub_handler(ActionName.LOOK_AROUND, mood=DEFAULT))
    ACTION_REGISTRY.attach_handler(ActionName.SEARCH_FOR_HUMAN, _stub_handler(ActionName.SEARCH_FOR_HUMAN, mood=SAD))
    ACTION_REGISTRY.attach_handler(ActionName.LISTEN_TO_USER, _stub_handler(ActionName.LISTEN_TO_USER, mood=DEFAULT))
    ACTION_REGISTRY.attach_handler(ActionName.EMERGENCY_SHUTDOWN, _stub_handler(ActionName.EMERGENCY_SHUTDOWN, mood=TIRED))

def main(camera_index: int = 0, enable_audio: bool = True, show_preview: bool = False):
    print("[Pixi] Booting up System...")

    # 1. Initialize Core
    state = StateManager()
    try:
        brain = LocalBrain(state_manager=state)
        llm_engine = ReasoningEngine(state_manager=state) if enable_audio else None
    except Exception as e:
        print(f"[Pixi] Brain Error: {e}")
        return

    # 2. Initialize Hardware (Display & Eyes)
    print("[Pixi] Initializing Eyes...")
    eyes, display = setup_display()
    
    if eyes:
        # Make eyes accessible from state for handlers
        state.eyes = eyes
        attach_real_handlers(state)
        print("[Pixi] Eyes & Motors Connected to Action System.")
    else:
        print("[Pixi] Running without eyes (Stubbed).")
        from pixi.core.actions import attach_stub_handlers
        attach_stub_handlers(state_manager=state)

    # 3. Initialize ESP32 Touch Sensor
    esp32_ser = None
    try:
        ESP32_PORT = '/dev/ttyACM0'
        esp32_ser = serial.Serial(ESP32_PORT, 115200, timeout=0.1)
        time.sleep(0.5)
        print(f"[Pixi] ESP32 Touch Sensor connected on {ESP32_PORT}")
    except Exception as e:
        print(f"[Pixi] ESP32 Touch Sensor not available: {e}")
        esp32_ser = None

    # 4. Initialize Audio
    hotword = None
    recorder = None
    recognizer = None
    if enable_audio:
        try:
            hotword = HotwordDetector(access_key=None) 
            hotword.start()
            rec_config = SpeechCaptureConfig(silence_threshold=500.0)
            recorder = SpeechRecorder(rec_config)
            
            root_dir = Path(__file__).resolve().parent.parent
            model_dir = root_dir / "models" / "audio"
            vosk_folders = list(model_dir.glob("vosk-model*"))
            if vosk_folders:
                recognizer = VoskSpeechRecognizer(model_path=vosk_folders[0])
            print("[Pixi] Audio System: ON")
        except Exception as e:
            print(f"[Pixi] Audio Error: {e}")

    # 5. Initialize Vision (Native Pipe Method)
    print("[Pixi] Initialization: Starting native rpicam-vid process...")
    W, H = 640, 480
    FRAME_SIZE = int(W * H * 1.5)
    cmd = [
        "rpicam-vid", "-t", "0", "--inline", "--nopreview", 
        "--width", str(W), "--height", str(H), 
        "--framerate", "30", "--codec", "yuv420", "-o", "-"
    ]
    cam_process = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=2*FRAME_SIZE)
    time.sleep(2.0)

    print("[Pixi] System Online. Starting Life Loop...")
    
    # --- Display Update Throttling ---
    last_display_update = time.time()
    DISPLAY_INTERVAL = 1.0 / 30.0 # 30 FPS for eyes

    # --- START RENDER LOOP THREAD ---
    stop_event = threading.Event()
    render_thread = threading.Thread(target=render_loop, args=(eyes, display, stop_event))
    render_thread.start()

    try:
        while True:
            loop_start = time.time()

            # --- A. SENSE (ESP32 Touch Sensor) ---
            if esp32_ser and esp32_ser.in_waiting > 0:
                try:
                    line = esp32_ser.readline().decode('utf-8', errors='ignore').strip()
                    print(f"[Pixi] ESP32 received: '{line}'")  # Debug
                    if line == "TOUCH":
                        print("[Pixi] 👆 Touch detected!")
                        action_desc = ACTION_REGISTRY.get(ActionName.ENJOY_TOUCH)
                        if action_desc:
                            print("[Pixi] Dispatching ENJOY_TOUCH action...")  # Debug
                            action_desc.dispatch()
                        else:
                            print("[Pixi] ERROR: ENJOY_TOUCH action not found!")  # Debug
                except Exception as e:
                    print(f"[Pixi] ESP32 serial error: {e}")  # Debug

            # --- B. SENSE (Vision) ---
            raw_bytes = cam_process.stdout.read(FRAME_SIZE)
            if len(raw_bytes) != FRAME_SIZE:
                print("[Pixi] Camera lost.")
                break
            
            yuv = np.frombuffer(raw_bytes, dtype=np.uint8).reshape((int(H * 1.5), W))
            frame = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420)

            # --- C. SENSE (Audio) ---
            is_listening = False
            if hotword:
                events = hotword.drain_events()
                if any(e.summary == "hotword_detected" for e in events):
                    print("\n[Pixi] ! HEARD WAKE WORD !")
                    
                    if ACTION_REGISTRY.get(ActionName.LISTEN_TO_USER):
                        ACTION_REGISTRY.get(ActionName.LISTEN_TO_USER).dispatch()
                    
                    if recorder and recognizer and llm_engine:
                        print("[Pixi] Listening...")
                        audio_data = recorder.capture()
                        user_text = recognizer.transcribe_text(audio_data)
                        if user_text:
                            print(f"[User] '{user_text}'")
                            action_response = llm_engine.decide_action_from_text(user_text)
                            print(f"[Pixi] Reaction: {action_response.value}")
                            
                            descriptor = ACTION_REGISTRY.get(action_response)
                            if descriptor:
                                descriptor.dispatch()
                            
                            time.sleep(2.0)
            
            # --- D. THINK (Utility AI) ---
            decision = brain.decide(frame=frame, is_listening=is_listening)

            # --- D2. EYE TRACKING (face -> direction) ---
            face = decision.get("face_data")
            if face and eyes is not None:
                cx = face.get("center_x", 0.5)
                cy = face.get("center_y", 0.5)
                direction = coords_to_direction(cx, cy)
                try:
                    eyes.position = direction
                except Exception:
                    pass

            # --- D3. MOOD MAPPING ---
            current_state = state.get_state()
            pixi_mood = current_state.get("mood", "curious")
            try:
                target = DEFAULT
                if pixi_mood == "happy": target = HAPPY
                elif pixi_mood == "sleepy": target = TIRED
                elif pixi_mood == "scared": target = TIRED
                elif pixi_mood == "lonely": target = DEFAULT
                elif pixi_mood == "curious": target = DEFAULT
                if eyes.mood != target:
                    eyes.mood = target
            except Exception:
                pass

            # --- E. ACT (Dispatch) ---
            action_name = decision["action"]
            action_desc = ACTION_REGISTRY.get(action_name)
            
            if action_desc:
                action_desc.dispatch(
                    face_data=decision.get("face_data"), 
                    gesture=decision.get("gesture")
                )
            
            # --- F. PREVIEW ---
            if show_preview:
                cv2.imwrite("debug.jpg", frame)

    except KeyboardInterrupt:
        print("\n[Pixi] Shutting down...")
    finally:
        HARDWARE.stop_motors()
        cam_process.terminate()
        stop_event.set()
        render_thread.join()
        if esp32_ser:
            esp32_ser.close()
        if display:
            from PIL import Image
            display.image(Image.new("RGB", (320, 240), (0, 0, 0))) # Clear
        if hotword:
            hotword.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-audio", action="store_false", dest="enable_audio")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    
    main(enable_audio=args.enable_audio, show_preview=args.preview)