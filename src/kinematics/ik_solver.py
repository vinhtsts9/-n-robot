import ikpy.chain
import numpy as np
import os

class IKSolver:
    """
    IKSolver handles Inverse Kinematics calculations using ikpy.
    It translates a target 3D position (X, Y, Z) into required joint angles.
    """
    def __init__(self, urdf_path):
        """
        Initialize the kinematic chain from a URDF file.
        Note: You can export URDF from CoppeliaSim or use a standard one like UR5 or Niryo.
        """
        if not os.path.exists(urdf_path):
            raise FileNotFoundError(f"URDF file not found at {urdf_path}")
            
        self.chain = ikpy.chain.Chain.from_urdf_file(urdf_path)
        print(f"Kinematic Chain loaded from {urdf_path}")
        print(f"Number of joints: {len(self.chain.links)}")

    def solve(self, target_position, target_orientation=None, current_joints=None):
        """
        Solve IK for a target position [x, y, z].
        
        Math Explanation:
        Inverse Kinematics finds the vector of joint angles θ such that:
        ForwardKinematics(θ) = Target Pose
        
        Using ikpy's optimization-based solver (usually Levenberg-Marquardt).
        """
        # Ensure target_position is a 1D array with 3 elements [x, y, z]
        if isinstance(target_position, np.ndarray):
            target_pos = target_position.flatten()[:3].astype(float)
        else:
            target_pos = np.array(target_position, dtype=float).flatten()[:3]
        
        # Ensure it's exactly shape (3,)
        target_pos = np.atleast_1d(target_pos).reshape(3,)
        
        # Handle current_joints: URDF has 7 links (1 fixed base + 6 active)
        # But CoppeliaSim only provides 6 joint values
        # ikpy needs all 7 values including the fixed base (which should be 0)
        if current_joints is not None:
            current_joints_array = np.array(current_joints, dtype=float)
            if len(current_joints_array) == 6:
                # Prepend 0 for fixed base link
                current_joints_array = np.concatenate([[0.0], current_joints_array])
                
            # Clip joints to respect URDF limits to prevent "x0 is infeasible"
            for i, link in enumerate(self.chain.links):
                if i < len(current_joints_array) and link.bounds:
                    lower, upper = link.bounds
                    # Add a tiny margin float precision issues with scipy optimize
                    current_joints_array[i] = np.clip(current_joints_array[i], lower + 1e-6, upper - 1e-6)
                    
            current_joints = current_joints_array
        
        # Create 4x4 Transformation Matrix (for reference/debugging)
        target_matrix = np.eye(4)
        target_matrix[:3, 3] = target_pos
        if target_orientation is not None:
            target_matrix[:3, :3] = target_orientation

        # Solve IK - pass 3D position only
        try:
            joint_angles = self.chain.inverse_kinematics(
                target_pos,
                initial_position=current_joints
            )
        except Exception as e:
            print(f"IK Solve Error: {e}")
            print(f"  target_pos shape: {target_pos.shape}, dtype: {target_pos.dtype}")
            print(f"  target_pos value: {target_pos}")
            if current_joints is not None:
                print(f"  current_joints shape: {np.array(current_joints).shape}")
            raise
        
        return joint_angles

    def get_forward_kinematics(self, joint_angles):
        """
        Calculate the current End Effector position based on joint angles.
        Useful for verification.
        """
        return self.chain.forward_kinematics(joint_angles)[:3, 3]
