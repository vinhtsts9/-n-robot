import sys
import os
import time
import numpy as np

# Add src to the path for importing modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from sim.zmq_bridge import SimBridge
from vision.hand_tracker import VisionEngine
from kinematics.ik_solver import IKSolver
from utils.workspace_mapper import WorkspaceMapper
from utils.filters import OneEuroFilter
from utils.state_machine import GestureStateMachine, SystemState
from utils.trajectory_manager import TrajectoryManager

class RobotController:
    """
    Main controller to orchestrate Vision, Kinematics, and Simulation.
    Follows SRP (Single Responsibility Principle) by delegating specific tasks.
    """
    def __init__(self, urdf_path):
        # Initialize modules
        self.sim_bridge = SimBridge()
        # Vision Engine with landmark visualization enabled
        self.vision = VisionEngine(draw_landmarks=True, target_fps=30)
        self.mapper = WorkspaceMapper(
            x_range=(-0.3, 0.3),  # Depends on the Robot in CoppeliaSim
            y_range=(-0.3, 0.3),
            z_range=(0.1, 0.6)
        )
        self.ik_solver = IKSolver(urdf_path)
        self.state_machine = GestureStateMachine()
        self.traj_manager = TrajectoryManager()
        
        # Playback variables
        self.playback_path = []
        self.playback_index = 0
        self.last_state = SystemState.IDLE
        
        # Jitter Filters (One for each coordinate X, Y, Z)
        # Parameters: frequency=100Hz, min_cutoff=1.0, beta=0.01 (beta controls lag vs noise)
        self.filters = [
            OneEuroFilter(freq=100, min_cutoff=1.0, beta=0.01),
            OneEuroFilter(freq=100, min_cutoff=1.0, beta=0.01),
            OneEuroFilter(freq=100, min_cutoff=1.0, beta=0.01)
        ]
        
        # Joint names — phải khớp CHÍNH XÁC tên object trong CoppeliaSim scene.
        # UR5 trong CoppeliaSim thường dùng tên: /UR5/joint1 .. /UR5/joint6
        # Nếu sai → bấm "🔍 Scan Joints" trong Dashboard để xem tên đúng.
        self.joint_names = ['UR5_joint1', 'UR5_joint2', 'UR5_joint3', 'UR5_joint4', 'UR5_joint5', 'UR5_joint6']
        self.joint_handles = []

    def _auto_detect_joints(self):
        """Tự động scan tất cả joint trong scene, trả về list path."""
        try:
            handles = self.sim_bridge.sim.getObjectsInTree(
                self.sim_bridge.sim.handle_scene,
                self.sim_bridge.sim.object_joint_type, 0
            )
            paths = []
            for h in handles:
                try:
                    alias = self.sim_bridge.sim.getObjectAlias(h, 4)
                except Exception:
                    alias = self.sim_bridge.sim.getObjectAlias(h, 1)
                paths.append(alias)
            return paths
        except Exception as e:
            print(f"Auto-detect joints failed: {e}")
            return []


    def start_system(self):
        # 1. Start Vision
        if not self.vision.start():
            print("Failed to start Vision Engine.")
            return False
            
        # 2. Connect to Sim
        if not self.sim_bridge.connect():
            print("Failed to connect to CoppeliaSim.")
            self.vision.stop()
            return False
            
        # 3. Cache joint handles — thử tên mặc định trước
        print(f"Looking for joints: {self.joint_names}")
        self.joint_handles = self.sim_bridge.get_joint_handles(self.joint_names)
        valid_handles = [h for h in self.joint_handles if h != -1]

        # 4. Nếu không tìm thấy → Auto-detect TẤT CẢ TAY ĐÒN BẰNG ID (Direct Handle API)
        if not valid_handles:
            print("⚠️  Default joint names not found. Searching for internal Joint IDs directly...")
            detected_handles = self.sim_bridge.get_all_joint_handles_directly()
            if detected_handles:
                print(f"✅ Auto-detected {len(detected_handles)} internal joint handle(s): {detected_handles}")
                self.joint_handles = detected_handles
                # Generate fake names just so we have the same length
                self.joint_names = [f"auto_joint_{i}" for i in range(len(detected_handles))]
                valid_handles = self.joint_handles
            
        # 5. Final check
        if not valid_handles:
            print("ERROR: No joints found even after checking internal IDs!")
            print("  → Kiểm tra: CoppeliaSim scene có robot chưa? Đã bấm Play (▶) chưa?")
            self.vision.stop()
            return False
        
        if len(valid_handles) < len(self.joint_names):
            print(f"WARNING: Only {len(valid_handles)}/{len(self.joint_names)} joints found. Continuing anyway.")
        
        print(f"✅ Robot System fully initialized. Using {len(valid_handles)} joints.")
        return True


    def run_control_loop(self):
        print("Running Control Loop. Tracking Hand... (Ctrl+C to Stop)")
        try:
            while True:
                # 1. Get Hand Coordinates and Landmarks
                landmarks = self.vision.get_landmarks()
                
                # Check for State Transitions
                current_state = self.state_machine.current_state
                
                # IDLE -> RECORDING
                if self.last_state == SystemState.IDLE and current_state == SystemState.RECORDING:
                    self.traj_manager.start_recording()
                
                # RECORDING -> IDLE or PLAYING (Save first)
                if self.last_state == SystemState.RECORDING and current_state in [SystemState.IDLE, SystemState.PLAYING]:
                    self.traj_manager.save_to_file()
                    
                # HƯỚNG TỪ IDLE/RECORDING -> PLAYING (Load and Setup)
                if self.last_state in [SystemState.IDLE, SystemState.RECORDING] and current_state == SystemState.PLAYING:
                    print("\n[HỆ THỐNG] Đang chuẩn bị dữ liệu phát lại...")
                    if self.traj_manager.load_from_file():
                        self.playback_path = self.traj_manager.get_interpolated_trajectory(sample_rate_hz=100)
                        self.playback_index = 0
                        self.playback_start_time = time.time()
                        if len(self.playback_path) == 0:
                            print("[LỖI] Dữ liệu quỹ đạo rỗng! Máy sẽ trở về IDLE.")
                            self.state_machine.current_state = SystemState.IDLE
                            current_state = SystemState.IDLE
                    else:
                        print("[LỖI] Tải dữ liệu thất bại, trở về IDLE.")
                        self.state_machine.current_state = SystemState.IDLE
                        current_state = SystemState.IDLE
                
                self.last_state = current_state

                # 2. Update Gesture State Machine
                gesture = "NONE"
                if landmarks:
                    gesture = self.state_machine.detect_gesture(landmarks)
                    self.state_machine.update_state(gesture)

                # 3. Process Logic based on State
                target_angles = None
                gripper_open = 1 # Mặc định mở

                if current_state == SystemState.PLAYING:
                    # PLAYBACK MODE: Đồng bộ theo thời gian thực để không bị chậm
                    elapsed_time = time.time() - getattr(self, 'playback_start_time', time.time())
                    self.playback_index = int(elapsed_time * 100) # sample_rate_hz = 100
                    
                    if self.playback_index < len(self.playback_path):
                        play_data = self.playback_path[self.playback_index]
                        
                        # Fix lỗi nếu load phải file trajectory.json cũ chỉ có [X, Y, Z]
                        if len(play_data) < 6:
                            print("\n[Lỗi] File trajectory cũ (chỉ có XYZ). Hãy tạo Record mới để sử dụng.")
                            self.state_machine.current_state = SystemState.IDLE
                            continue
                            
                        # Ép kiểu rõ ràng sang list float bản địa của Python (Tránh lỗi ZMQ với np.float64)
                        target_angles = [float(a) for a in play_data[:6]]
                        
                        if len(play_data) >= 7:
                            gripper_open = int(play_data[6])
                    else:
                        print("\n[Playback] Finished.")
                        self.state_machine.current_state = SystemState.IDLE
                        continue
                else:
                    # TRACKING / RECORDING MODE 
                    # Điều khiển khớp (Joint Control) bằng Landmark 9
                    target_angles = None
                    gripper_open = 1  # 1: Mở (luôn mở vì đã bỏ chức năng kẹp)
                    
                    if landmarks:
                        if 9 in landmarks:
                            lm9 = landmarks[9]
                            # Lọc nhiễu cho tọa độ điểm 9
                            smooth_x = self.filters[0](lm9['x'], time.time())
                            smooth_y = self.filters[1](lm9['y'], time.time())
                            
                            # --- Ánh xạ Tọa Độ sang Góc Khớp ---
                            # X = Xoay quanh đế (Joint 1). Hình ảnh X từ 0 -> 1. 
                            j1_target = np.interp(smooth_x, [0.2, 0.8], [1.57, -1.57])
                            
                            # Y = Hạ thấp trục (Joint 2). Hình ảnh Y từ 0 (Lên) -> 1 (Xuống)
                            j2_target = np.interp(smooth_y, [0.4, 0.9], [-1.0, 1.0])
                            
                            # Cố định các góc của cổ tay cho tay vuông góc
                            target_angles = [j1_target, j2_target, -1.57, -1.57, -1.57, 0.0]

                            # If recording, save the point (angles + gripper state)
                            if current_state == SystemState.RECORDING:
                                record_data = list(target_angles) + [gripper_open]
                                self.traj_manager.record_step(record_data)
                        else:
                            time.sleep(0.01)
                            continue
                    else:
                        if not landmarks:
                            print(f"\rScanning for hand... State: {current_state.name}", end="")
                        time.sleep(0.01)
                        continue

                # 4. Write to Sim if we have target angles
                if target_angles is not None:
                    # Ghi lệnh tới các khớp
                    self.sim_bridge.write_joints(self.joint_handles, target_angles)
                    
                    # Gửi thêm lệnh kẹp (tùy thuộc vào model trong sim, ví dụ đóng/mở gripper)
                    try:
                        self.sim_bridge.sim.setInt32Signal('gripper_open', int(gripper_open))
                    except Exception:
                        pass
                        
                    # 5. Output Debug Info
                    j1_disp = target_angles[0]
                    j2_disp = target_angles[1]
                    print(f"\rState: {current_state.name:9} | Gripper: {'MỞ' if gripper_open==1 else 'ĐÓNG'} | J1: {j1_disp:.2f} | J2: {j2_disp:.2f}     ", end="")
                    
                time.sleep(0.01) # 100Hz control loop
                
        except KeyboardInterrupt:
            print("\nShutting down controller...")
        finally:
            self.vision.stop()

if __name__ == "__main__":
    # Path to robot URDF - usually exported from CoppeliaSim or found online
    # For testing, you must provide a valid robot URDF here.
    URDF_FILE = "robot_description.urdf" 
    
    if not os.path.exists(URDF_FILE):
        print(f"Error: No URDF found at {URDF_FILE}. Please provide a valid URDF file for your robot.")
    else:
        controller = RobotController(URDF_FILE)
        if controller.start_system():
            controller.run_control_loop()
