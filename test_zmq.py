import sys
import os

# Add src to the path for importing modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from sim.zmq_bridge import SimBridge

def main():
    print("--- ZMQ Bridge Connection Test ---")
    bridge = SimBridge()
    
    if bridge.connect():
        # Check if simulation is running
        status = bridge.sim.getSimulationState()
        print(f"Simulation State: {status}") # 0: stopped, 1: running, 2: paused
        
        # Test latency
        bridge.test_latency(iterations=100)
        
        # Optionally, check joint handles if a generic name is provided
        # joint_name = 'Joint1' 
        # handle = bridge.get_joint_handles([joint_name])
        # print(f"Handle for '{joint_name}': {handle}")
        
    else:
        print("\n[!] Please ensure CoppeliaSim is running and has the ZMQ Remote API enabled.")
        print("Required Python Package: pip install coppelia-zmqremoteapi-client")

if __name__ == "__main__":
    main()
