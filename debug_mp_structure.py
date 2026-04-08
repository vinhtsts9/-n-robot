import sys
import os
import mediapipe as mp

print("Python Version:", sys.version)
print("MediaPipe File:", mp.__file__)
print("Current Working Directory:", os.getcwd())
print("System Path:")
for path in sys.path:
    print(f"  {path}")

print("\nContent of MediaPipe folder:")
mp_dir = os.path.dirname(mp.__file__)
try:
    print(os.listdir(mp_dir))
    
    # Check if solutions exists
    sol_path = os.path.join(mp_dir, "solutions")
    if os.path.exists(sol_path):
        print("\n'solutions' folder EXISTS at:", sol_path)
        print("Content of 'solutions':", os.listdir(sol_path))
    else:
        print("\n'solutions' folder DOES NOT EXIST!")
except Exception as e:
    print("Error listing dir:", e)
