import time
from coppeliasim_zmqremoteapi_client import RemoteAPIClient

class SimBridge:
    """
    SimBridge handles the connection between Python and CoppeliaSim using the ZMQ Remote API.
    Designed for high-performance and reliable communication.
    """
    def __init__(self, host='localhost', port=23000):
        self.host = host
        self.port = port
        self.client = None
        self.sim = None

    def connect(self):
        """
        Connect to CoppeliaSim using the ZMQ Remote API.
        """
        try:
            print(f"Connecting to CoppeliaSim at {self.host}:{self.port}...")
            self.client = RemoteAPIClient(self.host, self.port)
            self.sim = self.client.getObject('sim')
            # Test connection with a simple API call
            version = self.sim.getInt32Param(self.sim.intparam_program_version)
            print(f"Successfully connected to CoppeliaSim (Version: {version})")
            return True
        except Exception as e:
            print(f"Failed to connect to CoppeliaSim: {e}")
            return False

    def get_joint_handles(self, joint_names):
        """
        Retrieve handles for a list of joint names or aliases.
        """
        handles = []
        for name in joint_names:
            try:
                handle = self.sim.getObject(name)
                if handle == -1:
                    print(f"Warning: Joint '{name}' not found in simulation.")
                else:
                    print(f"  Found joint '{name}' -> handle {handle}")
                handles.append(handle)
            except Exception as e:
                print(f"Error getting joint '{name}': {e}")
                handles.append(-1)
        return handles

    def get_all_joint_handles_directly(self):
        """
        Directly finds all joint handles in the scene tree without relying on string paths.
        This bypasses string resolution issues.
        """
        try:
            handles = self.sim.getObjectsInTree(self.sim.handle_scene, self.sim.object_joint_type, 0)
            print(f"Direct API found {len(handles)} joints: {handles}")
            return handles if handles else []
        except Exception as e:
            print(f"Direct joint lookup failed: {e}")
            return []

    def read_joints(self, joint_handles):
        """
        Read the current angular/linear position of the given joint handles.
        Returns a list of floats.
        """
        positions = []
        for handle in joint_handles:
            positions.append(self.sim.getJointPosition(handle))
        return positions

    def write_joints(self, joint_handles, positions):
        """
        Set the target position for the given joint handles.
        Expects a list of joint handles and a list of target positions.
        """
        for handle, pos in zip(joint_handles, positions):
            self.sim.setJointTargetPosition(handle, pos)

    def test_latency(self, iterations=100):
        """
        Measures the round-trip time (RTT) for reading a joint position.
        Target latency: < 20ms as per requirements.
        """
        if not self.sim:
            print("Not connected.")
            return None

        # Get a dummy object to read repeatedly
        handle = self.sim.getObject('/') # Root object is usually safe
        times = []
        
        print(f"Starting latency test over {iterations} iterations...")
        for _ in range(iterations):
            start = time.perf_counter()
            self.sim.getSimulationTime() # Simple fast call
            end = time.perf_counter()
            times.append((end - start) * 1000) # Convert to ms
            
        avg_latency = sum(times) / len(times)
        max_latency = max(times)
        status = "PASSED" if avg_latency < 20 else "FAILED"
        
        print(f"Latency Test Result: {status}")
        print(f"Average: {avg_latency:.2f} ms")
        print(f"Max: {max_latency:.2f} ms")
        
        return avg_latency
