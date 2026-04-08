import mediapipe as mp
print("MediaPipe version:", mp.__version__)
print("MediaPipe file:", mp.__file__)
try:
    print("Solutions available:", dir(mp.solutions))
except AttributeError:
    print("mp.solutions is NOT available")
    import mediapipe.python.solutions as solutions
    print("Imported mediapipe.python.solutions instead")
    print("Sub-solutions:", dir(solutions))
