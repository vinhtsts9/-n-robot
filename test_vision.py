import sys
import os
import time

# Add src to the path for importing modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from vision.hand_tracker import VisionEngine

def main():
    print("--- Vision Engine Hand Tracking Test ---")
    vision = VisionEngine()
    
    if vision.start():
        print("Move your hand in front of the camera (Press Ctrl+C to stop)...")
        try:
            while True:
                landmarks = vision.get_landmarks()
                if 0 in landmarks: # Wrist exists
                    wrist_x = round(landmarks[0]['x'], 3)
                    wrist_y = round(landmarks[0]['y'], 3)
                    print(f"\rWrist detected at: X={wrist_x}, Y={wrist_y}     ", end="")
                else:
                    print(f"\rScanning for hand...                     ", end="")
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\nStopping...")
            vision.stop()
    else:
        print("\n[!] Please ensure your webcam is connected and 'mediapipe', 'opencv-python' are installed.")

if __name__ == "__main__":
    main()
