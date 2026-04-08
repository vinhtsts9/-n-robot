from enum import Enum

class SystemState(Enum):
    IDLE = 0
    RECORDING = 1
    PLAYING = 2

class GestureStateMachine:
    """
    GestureStateMachine translates hand landmarks into high-level system states.
    Uses finger counting and specific hand poses to trigger actions.
    """
    def __init__(self):
        self.current_state = SystemState.IDLE
        self.consecutive_frames = 0
        self.last_detected_gesture = "NONE"
        
    def detect_gesture(self, landmarks):
        """
        Interprets landmarks to identify gestures:
        - PINKY_UP (Only pinky extended): Trigger RECORDING
        - OK (Thumb and Index tips close): Trigger SAVE (IDLE)
        - VICTORY (Index and Middle up): Trigger PLAYBACK
        - FIST is no longer here to prevent conflict with Gripper.
        """
        if not landmarks:
            return "NONE"

        # Landmark indices
        THUMB_TIP = 4
        INDEX_TIP = 8
        MIDDLE_TIP = 12
        RING_TIP = 16
        PINKY_TIP = 20
        WRIST = 0

        # Simple finger status (Up or Down) based on Y coordinate relative to mid-joint
        fingers = []
        
        # Thumb (Special case: X and Y distance approximation)
        if landmarks[THUMB_TIP]['x'] > landmarks[THUMB_TIP - 1]['x']:
            fingers.append(1)
        else:
            fingers.append(0)

        # Other 4 fingers
        for tip in [INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]:
            if landmarks[tip]['y'] < landmarks[tip - 2]['y']:
                fingers.append(1) # Finger is up
            else:
                fingers.append(0) # Finger is down

        total_fingers = sum(fingers)
        
        # Cập nhật: Tách biệt hoàn toàn tín hiệu điều khiển trạng thái
        
        # 1. PINKY_UP (Chỉ ngón út giơ lên) -> RECORDING
        if total_fingers == 1 and fingers[4] == 1:
            return "PINKY_UP"
        
        # 2. VICTORY (Ngón trỏ và ngón giữa giơ lên hình chữ V) -> PLAYING
        if total_fingers == 2 and fingers[1] == 1 and fingers[2] == 1:
            return "VICTORY"
            
        # 3. OK Gesture (Ngón cái và ngón trỏ tạo hình tròn, 3 ngón kia giơ lên) -> IDLE / SAVE
        if total_fingers >= 3 and fingers[1] == 0:
            return "OK"
            
        return "UNKNOWN"

    def update_state(self, gesture):
        """
        State Machine Logic with Debouncing:
        Requires the same gesture for 15 frames (~0.5s) to trigger state change safely.
        """
        if gesture == self.last_detected_gesture and gesture not in ["NONE", "UNKNOWN"]:
            self.consecutive_frames += 1
        else:
            self.consecutive_frames = 0
            self.last_detected_gesture = gesture
            
        # Yêu cầu giữ hình dáng tay trong 15 frames liên tiếp (chống nhiễu khi vừa xòe/nắm tay)
        if self.consecutive_frames >= 15:
            if self.current_state == SystemState.IDLE:
                if gesture == "PINKY_UP":
                    self.current_state = SystemState.RECORDING
                    self.consecutive_frames = 0 # reset
                elif gesture == "VICTORY":
                    self.current_state = SystemState.PLAYING
                    self.consecutive_frames = 0
                    
            elif self.current_state == SystemState.RECORDING:
                if gesture == "OK":
                    self.current_state = SystemState.IDLE
                    self.consecutive_frames = 0
                elif gesture == "VICTORY":
                    self.current_state = SystemState.PLAYING
                    self.consecutive_frames = 0
                    
            elif self.current_state == SystemState.PLAYING:
                if gesture == "OK" or gesture == "PINKY_UP":
                    self.current_state = SystemState.IDLE
                    self.consecutive_frames = 0
        
        return self.current_state
