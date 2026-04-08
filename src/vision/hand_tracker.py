import cv2
import threading
import time
import sys

# DEBUG: Check where mediapipe is
try:
    import mediapipe
    print(f"DEBUG: MediaPipe found at {mediapipe.__file__}")
except Exception as e:
    print(f"DEBUG: MediaPipe import error: {e}")

# EXTREMELY RESILIENT IMPORT
mp_hands = None
mp_drawing = None

def load_mediapipe():
    global mp_hands, mp_drawing
    # Plan A: Direct submodule
    try:
        import mediapipe.solutions.hands as h
        import mediapipe.solutions.drawing_utils as d
        mp_hands = h
        mp_drawing = d
        return True
    except (ImportError, AttributeError):
        pass
    
    # Plan B: Via python.solutions
    try:
        from mediapipe.python.solutions import hands as h
        from mediapipe.python.solutions import drawing_utils as d
        mp_hands = h
        mp_drawing = d
        return True
    except (ImportError, AttributeError):
        pass
        
    # Plan C: Via generic solutions
    try:
        import mediapipe as mp
        mp_hands = mp.solutions.hands
        mp_drawing = mp.solutions.drawing_utils
        return True
    except (ImportError, AttributeError):
        pass
        
    return False

if not load_mediapipe():
    MP_AVAILABLE = False
else:
    MP_AVAILABLE = True

class VisionEngine:
    """
    VisionEngine encapsulates MediaPipe Hand Landmarking.
    Operates in a separate thread for high efficiency.
    Output is a thread-safe Dictionary of hand landmarks.
    """
    def __init__(self, camera_id=0, draw_landmarks=False, target_fps=30):
        self.camera_id = camera_id
        self.cap = None
        self.mp_hands = mp_hands
        self.mp_drawing = mp_drawing
        
        # Performance tuning
        self.draw_landmarks = draw_landmarks  # Skip drawing to reduce CPU load
        self.target_fps = target_fps
        self.frame_skip = 0  # Process every frame
        self.frame_count = 0
        
        self.hands = None
        if self.mp_hands:
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.7
            )
        else:
            print("VisionEngine: MediaPipe not available.")
        
        # Thread-safe data storage
        self.current_landmarks = {}
        self.current_frame = None  # To store the latest frame with drawings
        self.lock = threading.Lock()
        
        self.is_running = False
        self.thread = None
        self.frame_time = 1.0 / target_fps  # Target frame time

    def start(self):
        """
        Start the Vision thread.
        """
        self.cap = cv2.VideoCapture(self.camera_id)
        if not self.cap.isOpened():
            print(f"Error: Could not open camera {self.camera_id}")
            return False
        
        # Optimize camera settings for faster capture
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer size
        
        self.is_running = True
        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()
        print("Vision Engine started.")
        return True

    def _update(self):
        """
        Internal loop to capture and process frames.
        Optimized to reduce CPU load.
        """
        last_time = time.time()
        
        while self.is_running:
            success, frame = self.cap.read()
            if not success:
                time.sleep(0.01)
                continue
            
            # Skip frames to maintain target FPS
            self.frame_count += 1
            if self.frame_count % (self.frame_skip + 1) != 0:
                continue

            # Resize frame for faster processing (optional)
            # Temporarily disabled - uncomment if needed
            # frame = cv2.resize(frame, (640, 480))

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)

            temp_landmarks = {}
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Only draw if explicitly enabled (expensive operation)
                    if self.draw_landmarks and self.mp_drawing and self.mp_hands:
                        self.mp_drawing.draw_landmarks(
                            frame,
                            hand_landmarks,
                            self.mp_hands.HAND_CONNECTIONS)

                    for idx, lm in enumerate(hand_landmarks.landmark):
                        temp_landmarks[idx] = {
                            "x": lm.x,
                            "y": lm.y,
                            "z": lm.z
                        }

            # Convert to RGB for Streamlit display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            with self.lock:
                self.current_landmarks = temp_landmarks
                self.current_frame = frame_rgb

            # Control frame rate
            elapsed = time.time() - last_time
            if elapsed < self.frame_time:
                time.sleep(self.frame_time - elapsed)
            last_time = time.time()

        if self.cap:
            self.cap.release()

    def get_landmarks(self):
        with self.lock:
            return self.current_landmarks.copy()

    def get_frame(self):
        with self.lock:
            if self.current_frame is not None:
                return self.current_frame.copy()
            return None

    def stop(self):
        self.is_running = False
        if self.thread:
            self.thread.join()
        print("Vision Engine stopped.")
