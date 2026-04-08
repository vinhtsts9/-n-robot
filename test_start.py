import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
from main_controller import RobotController

print("Testing start_system()...")
c = RobotController('robot_description.urdf')
result = c.start_system()
print(f"start_system() returned: {result}")
