import streamlit as st
import pandas as pd
import numpy as np
import time
import os
import json
import threading

# Import the system modules
from main_controller import RobotController
from utils.state_machine import SystemState

# Cấu hình UI màn hình
st.set_page_config(page_title="Khung Lập Trình Robot Không Code", layout="wide", page_icon="🤖")

st.title("🤖 Bảng Điều Khiển Cánh Tay Robot")

# Check MediaPipe availability
from src.vision.hand_tracker import mp_hands
if mp_hands is None:
    st.error("### ❌ Lỗi thư viện MediaPipe")
    st.warning("Hệ thống phát hiện MediaPipe chưa được cài đặt đúng cách")
    st.stop()

st.markdown("---")

# Persistent State for the Robot Controller
if 'controller' not in st.session_state:
    st.session_state.controller = None
    st.session_state.system_thread = None
    st.session_state.running = False
    st.session_state.last_frame = np.zeros((480, 640, 3), dtype=np.uint8) # Khung hình đen mặc định để chống nháy

# Sidebar for Configuration
st.sidebar.header("⚙️ Cấu Hình Hệ Thống")
urdf_file = st.sidebar.text_input("Đường dẫn tệp URDF", "robot_description.urdf")
camera_id = st.sidebar.number_input("ID Camera", 0)

# Workspace Settings
st.sidebar.subheader("📐 Không Gian Hoạt Động (m)")
x_range = st.sidebar.slider("Biên độ trục X", -1.0, 1.0, (-0.3, 0.3))
y_range = st.sidebar.slider("Biên độ trục Y", -1.0, 1.0, (-0.3, 0.3))
z_range = st.sidebar.slider("Biên độ trục Z", 0.0, 1.0, (0.1, 0.6))

# --- Joint Name Scanner ---
st.sidebar.subheader("🔧 Công Cụ Gỡ Lỗi")
_scan_result_placeholder = st.empty()  # placeholder in main area for scan results

if st.sidebar.button("🔍 Quét Các Khớp Robot (Scan Joints)", use_container_width=True):
    try:
        from coppeliasim_zmqremoteapi_client import RemoteAPIClient
        _client = RemoteAPIClient('localhost', 23000)
        _sim = _client.getObject('sim')

        found_joints = []

        # Method 1: getObjectsInTree (recommended modern API)
        try:
            _handles = _sim.getObjectsInTree(_sim.handle_scene, _sim.object_joint_type, 0)
            for _h in _handles:
                try:
                    _alias = _sim.getObjectAlias(_h, 4)  # 4 = full path with /
                except Exception:
                    _alias = _sim.getObjectAlias(_h, 1)  # fallback: short name
                found_joints.append((_h, _alias))
        except Exception as _e1:
            # Method 2: index-based fallback
            _idx = 0
            while True:
                try:
                    _h = _sim.getObject('/', {'index': _idx, 'type': _sim.object_joint_type})
                    try:
                        _alias = _sim.getObjectAlias(_h, 4)
                    except Exception:
                        _alias = f"joint_{_idx}"
                    found_joints.append((_h, _alias))
                    _idx += 1
                except Exception:
                    break

        if found_joints:
            with _scan_result_placeholder.container():
                st.success(f"✅ Tìm thấy **{len(found_joints)} khớp** trong CoppeliaSim:")
                _rows = [{"Handle": h, "Tên Đường Dẫn (Path)": a} for h, a in found_joints]
                import pandas as _pd
                st.dataframe(_pd.DataFrame(_rows), use_container_width=True)
                _names_str = ", ".join([f"'{a}'" for _, a in found_joints])
                st.info(f"📋 Vui lòng sao chép dòng này vào tệp `main_controller.py`:")
                st.code(f"self.joint_names = [{_names_str}]", language="python")
        else:
            with _scan_result_placeholder.container():
                st.warning("⚠️ Không tìm thấy khớp robot (joint) nào!")
                st.markdown("""**Vui lòng kiểm tra:**
- CoppeliaSim đã bấm nút **Play (▶)** màu xanh chưa?
- Scene CoppeliaSim đã kéo (load) mô hình robot vào chưa?
- ZMQ Remote API đã được kích hoạt trong phần mềm sim chưa?""")
    except Exception as _e:
        with _scan_result_placeholder.container():
            st.error(f"❌ Lỗi kết nối tới CoppeliaSim: `{_e}`")

# Control Buttons
st.sidebar.markdown("---")
if not st.session_state.running:
    if st.sidebar.button("🚀 Khởi Động Hệ Thống", use_container_width=True):
        if os.path.exists(urdf_file):
            st.session_state.controller = RobotController(urdf_file)
            # Update bounds from UI
            st.session_state.controller.mapper.update_bounds(x_range, y_range, z_range)
            
            if st.session_state.controller.start_system():
                st.session_state.running = True
                # Run the control loop in a background thread to keep Streamlit responsive
                st.session_state.system_thread = threading.Thread(
                    target=st.session_state.controller.run_control_loop, 
                    daemon=True
                )
                st.session_state.system_thread.start()
                st.success("Hệ thống đã bắt đầu chạy!")
            else:
                st.error("❌ Không thể chạy hệ thống.")
                st.warning("""**Vui lòng kiểm tra:**
1. Phần mềm CoppeliaSim đã mở và cổng 23000 đang thông?
2. Đã bấm biểu tượng ▶ Play để mô phỏng chạy chưa?
3. Tên các khớp robot có đúng cấu hình không? (Bấm nút **🔍 Quét Các Khớp Robot** để lấy lại).""")
        else:
            st.error(f"Không tìm được tệp {urdf_file}")
else:

    if st.sidebar.button("🛑 Tắt Hệ Thống", type="primary", use_container_width=True):
        st.session_state.running = False
        if st.session_state.controller:
            st.session_state.controller.vision.stop()
        st.warning("Đã tắt hệ thống.")

# Main Dashboard Layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📡 Giám Sát Camera & Thông Số Trực Tiếp")
    # Chỉnh sửa UI tĩnh để độ cao không bị nhảy
    preview_holder = st.container()
    status_holder = st.container()
    
    with preview_holder:
        if 'last_frame' in st.session_state:
            preview_image = st.image(st.session_state.last_frame, use_column_width=True, channels="RGB")
        else:
            preview_image = st.empty()  # Thêm chỗ để hiện Camera
        
    with status_holder:
        info_col1, info_col2 = st.columns(2)
        status_metric = info_col1.empty()
        coords_metric = info_col2.empty()
        gesture_metric = st.empty()
        pb_metric = st.empty()

with col2:
    st.subheader("📂 Dữ Liệu Hoạt Động (Quỹ đạo 3D)")
    traj_file = "trajectory.json"
    
    # 🌟 Mới: Biến vẽ giao diện tĩnh và Bộ nhớ đệm (Cache) để chống giật
    try:
        if os.path.exists(traj_file) and os.path.getsize(traj_file) > 0:
            mtime = os.path.getmtime(traj_file)
            
            # Chỉ tốn CPU parse JSON nếu file thực sự bị thay đổi (giảm giật UI)
            if "last_mtime" not in st.session_state or st.session_state.last_mtime != mtime:
                st.session_state.last_mtime = mtime
                with open(traj_file, 'r') as f:
                    st.session_state.traj_data = json.load(f)
                    
            data = st.session_state.get("traj_data", [])
            
            if data and len(data) > 0:
                num_cols = len(data[0]) if len(data) > 0 else 0
                if num_cols >= 6: 
                    df = pd.DataFrame(data, columns=['Thời_Gian', 'J1_Đế', 'J2_Vai', 'J3_Khuỷu', 'J4', 'J5', 'J6', 'Gripper'] if num_cols==8 else ['Thời_Gian', 'J1', 'J2', 'J3', 'J4', 'J5', 'J6'])
                    st.line_chart(df[['J1_Đế', 'J2_Vai']] if num_cols==8 else df[['J1', 'J2']])
                elif num_cols == 4: # Cũ: time + X + Y + Z
                    df = pd.DataFrame(data, columns=['Thời_Gian', 'Trục_X', 'Trục_Y', 'Trục_Z'])
                    st.line_chart(df[['Trục_X', 'Trục_Y', 'Trục_Z']])
                else:
                    df = pd.DataFrame(data)
                    
                st.write(f"Đang hiển thị tệp: {traj_file} ({len(data)} tọa độ)")
            else:
                st.info("Chưa có ghi chép nào. Dùng hành động ngón Út (PINKY) để bắt đầu lưu thao tác!")
        else:
            st.info("Không tìm thấy dữ liệu. Giơ ngón Út (PINKY) để tiến hành quay quỹ đạo!")
    except Exception as e:
        st.error(f"⚠️ Không thể đọc file: {e}")

# Update Loop for UI
try:
    if st.session_state.running and st.session_state.controller:
        ctrl = st.session_state.controller
        
        # 1. Image Caching - Lấy hình ảnh và cập nhật bộ đệm để không bị mất/nháy
        frame = ctrl.vision.get_frame()
        if frame is not None:
            st.session_state.last_frame = frame
            
        # Luôn luôn bung ảnh lưu trong bộ nhớ ra để chống thụt vị trí
        preview_image.image(st.session_state.last_frame, use_column_width=True, channels="RGB")
            
        # 2. Update Status Metric
        state_name = ctrl.state_machine.current_state.name
        
        if state_name == "IDLE":     translated_state = "Đang Chờ (IDLE)"
        elif state_name == "RECORDING": translated_state = "Đang Ghi Quỹ Đạo 🔴"
        elif state_name == "PLAYING": translated_state = "Đang Phát Lại ▶️"
        else: translated_state = state_name
        
        status_metric.metric("Trạng Thái Hoạt Động", translated_state)
        
        # 3. Get latest Landmarks and update Metrics
        landmarks = ctrl.vision.get_landmarks()
        
        if 9 in landmarks:
            lm9 = landmarks[9]
            j1 = np.interp(lm9['x'], [0.2, 0.8], [1.57, -1.57])
            j2 = np.interp(lm9['y'], [0.4, 0.9], [-1.0, 1.0]) # Update mapped bounds matching UI / Controller
            
            # Đảm bảo dùng chung loại .metric để không bị đổi độ cao
            coords_metric.metric("Lệnh Điều Khiển Trực Tiếp", f"Đế:{j1:.2f} | Vai: {j2:.2f}")
            
            gesture = ctrl.state_machine.detect_gesture(landmarks)
            gesture_metric.markdown(f"🖐️ Nhận Diện Hành Động: **{gesture}**")
        else:
            coords_metric.metric("Lệnh Điều Khiển Trực Tiếp", "Đang chờ ngắm tay...")
            gesture_metric.markdown("🖐️ Nhận Diện Hành Động: **Không có tay trong hình**")

        # 4. Update Playback Progress & Control Button
        btn_col, slider_col = st.columns([1, 4])
        with btn_col:
             if st.button("▶️ Mở Chạy Lại", disabled=(state_name=="RECORDING")):
                 ctrl.state_machine.current_state = SystemState.PLAYING
                 
        with slider_col:
            if state_name == "PLAYING":
                progress = (ctrl.playback_index / len(ctrl.playback_path)) if ctrl.playback_path else 0
                pb_metric.progress(float(progress), text=f"Đang phát lại... ({ctrl.playback_index}/{len(ctrl.playback_path)})")
            elif state_name == "RECORDING":
                num_points = len(ctrl.traj_manager.recording_data)
                # Thanh màu xanh biểu thị đang ghi (CSS)
                pb_metric.markdown(
                    f"""<div style='background-color: #28a745; color: white; padding: 10px; border-radius: 5px; text-align: center; font-weight: bold;'>
                        🔴 ĐANG GHI HÌNH... (Đã lưu {num_points} tọa độ)
                    </div>""", 
                    unsafe_allow_html=True
                )
            else:
                pb_metric.progress(0.0, text="Hệ thống đang chờ (Hiện ngón út để xoá file cũ & thu âm mới)")

        # 5. Auto-refresh at 10Hz
        time.sleep(0.1)
        st.rerun()
except Exception as e:
    st.error(f"Bảng điều khiển gặp lỗi: {e}")
    st.session_state.running = False
