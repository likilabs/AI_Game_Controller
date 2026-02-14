import cv2
import mediapipe as mp
import numpy as np
import platform
import sys
import time

# --- 1. CROSS-PLATFORM INPUT ENGINE ---
# (No changes here, just standard setup)
class InputEngine:
    def __init__(self):
        self.os_type = platform.system()
        print(f"🚀 OS Detected: {self.os_type}")
        self.driver = None
        self.Key = None
        if self.os_type == "Windows":
            try:
                import pydirectinput # type: ignore
                self.driver = pydirectinput
                self.driver.FAILSAFE = False 
            except ImportError: sys.exit("Install pydirectinput")
        else:
            try:
                from pynput.keyboard import Key, Controller
                self.driver = Controller()
                self.Key = Key
            except ImportError: sys.exit("Install pynput")

    def tap(self, key):
        if self.os_type == "Windows": self.driver.press(key) 
        else:
            k = getattr(self.Key, key)
            self.driver.press(k); self.driver.release(k)

    def press(self, key):
        if self.os_type == "Windows": self.driver.keyDown(key)
        else: self.driver.press(getattr(self.Key, key))

    def release(self, key):
        if self.os_type == "Windows": self.driver.keyUp(key)
        else: self.driver.release(getattr(self.Key, key))

# --- 2. SIMPLIFIED CONTROLLER LOGIC ---
class AI_Game_Controller:
    def __init__(self):
        # --- CONFIGURATION ---
        # Vertical (Jump/Duck)
        self.JUMP_LINE = 0.49
        self.DUCK_LINE = 0.68
        
        # Horizontal (Simplified Zones - Wider Center)
        # Removed FAR lines. Widened these two.
        self.LEFT_LINE     = 0.38  # Moved left (was 0.42)
        self.RIGHT_LINE    = 0.63  # Moved right (was 0.58)

        self.input = InputEngine()
        
        # State Tracking
        self.current_vert_action = "neutral"
        self.last_zone = 0 # 0=Center, -1=Left, 1=Right

        self.key_map = {
            "jump": "up", "duck": "down",
            "left": "left", "right": "right"
        }

        # MediaPipe Setup
        try:
            self.mp_pose = mp.solutions.pose
            self.mp_drawing = mp.solutions.drawing_utils
        except AttributeError:
            import mediapipe.python.solutions.pose as mp_pose
            import mediapipe.python.solutions.drawing_utils as mp_drawing
            self.mp_pose = mp_pose
            self.mp_drawing = mp_drawing

        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5, 
            min_tracking_confidence=0.5, 
            model_complexity=0
        )

    def get_body_position(self, landmarks):
        l = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value]
        r = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
        return (l.x + r.x) / 2, (l.y + r.y) / 2

    def determine_zone(self, cx):
        """Calculates normalized zone (-1, 0, or 1)"""
        # Simplified logic: Only 3 zones now
        if cx < self.LEFT_LINE:     return -1   # Left Zone
        if cx > self.RIGHT_LINE:    return 1    # Right Zone
        return 0                                # Center Zone

    def process_logic(self, cx, cy):
        # --- 1. Vertical Logic (Hold-based) ---
        new_vert = "neutral"
        if cy < self.JUMP_LINE: new_vert = "jump"
        elif cy > self.DUCK_LINE: new_vert = "duck"

        if new_vert != self.current_vert_action:
            if self.current_vert_action != "neutral":
                self.input.release(self.key_map[self.current_vert_action])
            if new_vert != "neutral":
                self.input.press(self.key_map[new_vert])
            self.current_vert_action = new_vert

        # --- 2. Horizontal Logic (AUTO-CENTERING) ---
        current_zone = self.determine_zone(cx)
        
        if current_zone != self.last_zone:
            # Calculate direction moved (-1 = Leftward, +1 = Rightward)
            diff = current_zone - self.last_zone
            
            if diff < 0: 
                # Moved Leftward (e.g., Center->Left OR Right->Center)
                self.input.tap("left")
                print(f"Action: Tapped LEFT")
                
            elif diff > 0:
                # Moved Rightward (e.g., Center->Right OR Left->Center)
                self.input.tap("right")
                print(f"Action: Tapped RIGHT")
                
            self.last_zone = current_zone

        return new_vert, current_zone

    def draw_ui(self, frame, action, zone, cx, cy):
        h, w, _ = frame.shape
        
        # Draw Thresholds
        # Vertical (Yellow/Red)
        cv2.line(frame, (0, int(self.JUMP_LINE * h)), (w, int(self.JUMP_LINE * h)), (0, 255, 255), 2)
        cv2.line(frame, (0, int(self.DUCK_LINE * h)), (w, int(self.DUCK_LINE * h)), (0, 0, 255), 2)
        
        # Horizontal (Just the two white lines now, wider apart)
        cv2.line(frame, (int(self.LEFT_LINE * w), 0), (int(self.LEFT_LINE * w), h), (255, 255, 255), 2)
        cv2.line(frame, (int(self.RIGHT_LINE * w), 0), (int(self.RIGHT_LINE * w), h), (255, 255, 255), 2)

        # Draw User Dot
        px_cx, px_cy = int(cx * w), int(cy * h)
        # Green for center, Orange for activating a side zone
        color = (0, 255, 0) if zone == 0 else (0, 165, 255)
        cv2.circle(frame, (px_cx, px_cy), 15, color, -1)
        
        # Status Text
        status_text = f"V: {action.upper()}"
        if zone == -1: status_text += " | H: LEFT"
        elif zone == 1: status_text += " | H: RIGHT"
        else: status_text += " | H: CENTER"
        
        cv2.putText(frame, status_text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        return frame

    def run(self):
        cap = cv2.VideoCapture(0)
        cap.set(3, 640); cap.set(4, 480)
        
        print("\n--- SIMPLIFIED CONTROLLER ACTIVE ---")
        print("Wider center box. Auto-centering enabled.")

        try:
            while cap.isOpened():
                success, frame = cap.read()
                if not success: continue

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                rgb.flags.writeable = False 
                results = self.pose.process(rgb)
                
                cx, cy = 0.5, 0.5
                vert_action = "neutral"
                zone = 0

                if results.pose_landmarks:
                    self.mp_drawing.draw_landmarks(frame, results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)
                    cx, cy = self.get_body_position(results.pose_landmarks.landmark)
                    vert_action, zone = self.process_logic(cx, cy)

                frame = self.draw_ui(frame, vert_action, zone, cx, cy)
                cv2.imshow('AI Game Controller', frame)

                if cv2.waitKey(1) & 0xFF == ord('q'): break

        except KeyboardInterrupt: pass
        finally:
            if self.current_vert_action != "neutral":
                self.input.release(self.key_map[self.current_vert_action])
            cap.release()
            cv2.destroyAllWindows()

if __name__ == "__main__":
    app = AI_Game_Controller()
    app.run()