"""
Action handlers that control the eye animations
Connects Pixi actions to RoboEyes display
"""

from __future__ import annotations
from typing import Optional, Dict
from pixi.core.actions import ActionHandler, ActionName


def create_eye_handlers(eye_driver) -> Dict[ActionName, ActionHandler]:
    """
    Create action handlers that use the eye driver
    Returns a dict mapping ActionName -> handler function
    """
    
    def handle_follow_person(face_data: Optional[Dict] = None, **kwargs):
        """Look at and track detected person"""
        if face_data:
            eye_driver.look_at_face(face_data)
            eye_driver.stop_looking_around()
        eye_driver.set_mood("curious")
        eye_driver.update()
    
    def handle_search_for_human(face_data: Optional[Dict] = None, **kwargs):
        """Look around when searching"""
        eye_driver.look_around()
        eye_driver.set_mood("lonely")
        eye_driver.update()
    
    def handle_greet_happily(face_data: Optional[Dict] = None, **kwargs):
        """Happy greeting with sparkle reaction"""
        if face_data:
            eye_driver.look_at_face(face_data)
        eye_driver.set_mood("happy")
        eye_driver.add_reaction("sparkle", side="right")
        eye_driver.add_reaction("heart", side="left")
        eye_driver.update()
    
    def handle_enjoy_touch(face_data: Optional[Dict] = None, **kwargs):
        """Happy eyes and laugh on touch (matches test_touch_sensor.py)"""
        eye_driver.set_mood("happy")
        if hasattr(eye_driver, "curious"):
            eye_driver.curious = True
        if hasattr(eye_driver, "laugh"):
            eye_driver.laugh()
        eye_driver.update()
    
    def handle_listen(face_data: Optional[Dict] = None, **kwargs):
        """Alert listening eyes"""
        eye_driver.set_mood("alert")
        eye_driver.stop_looking_around()
        eye_driver.update()
    
    def handle_sleep(face_data: Optional[Dict] = None, **kwargs):
        """Close eyes for sleep"""
        eye_driver.set_mood("sleepy")
        eye_driver.close_eyes()
        eye_driver.add_reaction("zzz", side="right")
        eye_driver.update()
    
    def handle_scared(face_data: Optional[Dict] = None, **kwargs):
        """Scared expression"""
        eye_driver.set_mood("scared")
        eye_driver.add_reaction("exclamation", side="right")
        eye_driver.update()
    
    def handle_happy_dance(face_data: Optional[Dict] = None, **kwargs):
        """Excited eyes with stars"""
        eye_driver.set_mood("excited")
        eye_driver.add_reaction("star", side="right")
        eye_driver.add_reaction("music", side="left")
        eye_driver.update()
    
    def handle_wiggle(face_data: Optional[Dict] = None, **kwargs):
        """Playful wiggling"""
        eye_driver.set_mood("playful")
        eye_driver.add_reaction("fire", side="right")
        eye_driver.update()
    
    def handle_curious_tilt(face_data: Optional[Dict] = None, **kwargs):
        """Curious head tilt"""
        eye_driver.set_mood("curious")
        eye_driver.add_reaction("question", side="left")
        if face_data:
            eye_driver.look_at_face(face_data)
        eye_driver.update()
    
    def handle_look_around(face_data: Optional[Dict] = None, **kwargs):
        """Idle looking around"""
        eye_driver.look_around()
        eye_driver.set_mood("neutral")
        eye_driver.update()
    
    def handle_come_closer(face_data: Optional[Dict] = None, **kwargs):
        """Look at person while approaching"""
        if face_data:
            eye_driver.look_at_face(face_data)
        eye_driver.set_mood("happy")
        eye_driver.add_reaction("heart", side="right")
        eye_driver.update()
    
    def handle_ignore(face_data: Optional[Dict] = None, **kwargs):
        """Neutral expression"""
        eye_driver.set_mood("neutral")
        eye_driver.update()
    
    # Map actions to handlers
    handlers = {
        ActionName.FOLLOW_PERSON: handle_follow_person,
        ActionName.SEARCH_FOR_HUMAN: handle_search_for_human,
        ActionName.GREET_HAPPILY: handle_greet_happily,
        ActionName.ENJOY_TOUCH: handle_enjoy_touch,
        ActionName.LISTEN_TO_USER: handle_listen,
        ActionName.GO_TO_SLEEP: handle_sleep,
        ActionName.BACK_AWAY_SCARED: handle_scared,
        ActionName.DO_A_HAPPY_DANCE: handle_happy_dance,
        ActionName.WIGGLE_EXCITEDLY: handle_wiggle,
        ActionName.TILT_HEAD_CURIOUSLY: handle_curious_tilt,
        ActionName.LOOK_AROUND: handle_look_around,
        ActionName.COME_CLOSER: handle_come_closer,
        ActionName.IGNORE: handle_ignore,
    }
    
    return handlers
