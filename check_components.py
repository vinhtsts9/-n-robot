# Test script to verify all components are installed and working
import sys
import os

print("\n" + "="*50)
print("🔍 No-Code Robotic Framework - Component Check")
print("="*50 + "\n")

components = {
    "Python": "sys",
    "NumPy": "numpy",
    "SciPy": "scipy",
    "OpenCV": "cv2",
    "MediaPipe": "mediapipe",
    "IKPy": "ikpy",
    "Streamlit": "streamlit",
    "PyYAML": "yaml",
    "ZMQ": "zmq",
}

failed = []
success = []

for name, module in components.items():
    try:
        __import__(module)
        success.append(name)
        print(f"✓ {name:20} - OK")
    except ImportError as e:
        failed.append(name)
        print(f"✗ {name:20} - MISSING: {str(e)[:40]}")

print("\n" + "="*50)
print(f"Summary: {len(success)}/{len(components)} components installed")
print("="*50)

if failed:
    print(f"\n❌ Missing components: {', '.join(failed)}")
    print("\nFix with:")
    print("  venv_robot\\Scripts\\pip install -r requirements.txt")
    sys.exit(1)
else:
    print("\n✅ All components ready! You can run:")
    print("  streamlit run dashboard.py")
    sys.exit(0)
