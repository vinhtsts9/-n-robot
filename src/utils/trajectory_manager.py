import json
import time
import numpy as np
from scipy.interpolate import interp1d

class TrajectoryManager:
    """
    TrajectoryManager handles recording, saving, loading, and interpolating 
    robotic end-effector paths.
    """
    def __init__(self):
        self.recording_data = [] # List of [timestamp, x, y, z]
        self.start_time = 0

    def start_recording(self):
        self.recording_data = []
        self.start_time = time.time()
        print("\n[Trajectory] Recording started...")

    def record_step(self, coords):
        """
        Record a single point in space with a relative timestamp.
        coords: [x, y, z]
        """
        elapsed = time.time() - self.start_time
        self.recording_data.append([elapsed] + list(coords))

    def save_to_file(self, filename="trajectory.json"):
        if not self.recording_data:
            print("[Trajectory] Warning: No data to save.")
            return False
            
        try:
            with open(filename, 'w') as f:
                json.dump(self.recording_data, f, indent=4)
            print(f"[Trajectory] Successfully saved to {filename} ({len(self.recording_data)} points)")
            return True
        except Exception as e:
            print(f"[Trajectory] Error saving file: {e}")
            return False

    def load_from_file(self, filename="trajectory.json"):
        try:
            with open(filename, 'r') as f:
                self.recording_data = json.load(f)
            print(f"[Trajectory] Loaded {len(self.recording_data)} points from {filename}")
            return True
        except Exception as e:
            print(f"[Trajectory] Error loading file: {e}")
            return False

    def get_interpolated_trajectory(self, sample_rate_hz=50):
        """
        Interpolates the recorded data to a fixed frequency for smooth playback.
        Uses Linear Interpolation.
        
        Handles timestamps that don't start exactly at 0.0 by normalizing them.
        """
        if len(self.recording_data) < 2:
            return []

        data = np.array(self.recording_data)
        t = data[:, 0]
        points = data[:, 1:] # Tất cả các cột dữ liệu (góc khớp, kẹp...)
        
        # Normalize timestamps to start from 0
        t_min = t[0]
        t = t - t_min
        print(f"[Trajectory] Normalizing timestamps: first={t_min:.6f}, normalized range=[{t[0]:.6f}, {t[-1]:.6f}]")

        # Create interpolation functions for each axis/column
        num_cols = points.shape[1]
        interp_funcs = [interp1d(t, points[:, i], kind='linear') for i in range(num_cols)]

        # Generate new time steps starting from 0
        duration = t[-1]
        new_t = np.arange(0, duration, 1.0 / sample_rate_hz)
        
        print(f"[Trajectory] Interpolating {len(self.recording_data)} points to {len(new_t)} points at {sample_rate_hz}Hz for {num_cols} dimensions")
        
        interpolated_path = []
        for time_step in new_t:
            step_data = []
            for func in interp_funcs:
                step_data.append(float(func(time_step)))
            interpolated_path.append(step_data)
            
        return interpolated_path
