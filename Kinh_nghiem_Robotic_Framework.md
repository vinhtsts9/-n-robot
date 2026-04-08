# 📚 Sổ tay Kinh nghiệm - No-Code Robotic Framework

Tài liệu này tổng hợp lại các lỗi đã gặp và cách hệ thống được thiết lập để chạy ổn định, giúp tiết kiệm thời gian cho những lần chạy sau.

---

## 📊 Trạng thái Dự án (Cập nhật: 27/03/2026)

### ✅ Hoàn thành xong - Tất cả 3 Sprints (8/8 task)

**Sprint 1: The Connection (Foundation)** ✅

- [x] ZMQ Bridge - Kết nối Python ↔ CoppeliaSim (latency < 20ms)
- [x] Hand Tracker Service - MediaPipe Hand Landmarking
- [x] Basic Mapping - Normalize camera coords → Robot workspace

**Sprint 2: The Intelligence (Logic)** ✅

- [x] IK Solver - ikpy integration cho 6-DOF Robot (UR5)
- [x] Smoothing Filter - OneEuroFilter khử rung + noise

**Sprint 3: The Framework (Advanced Features)** ✅

- [x] Gesture State Machine - IDLE → RECORDING → PLAYING (Fist/OK/Victory)
- [x] Trajectory Recorder - JSON lưu trữ + Linear Interpolation
- [x] Web Dashboard - Streamlit UI với quản lý kịch bản

### 📦 Cấu trúc File hiện tại:

```
main_controller.py      → Orchestrator chính (Vision + Kinematics + Simulation)
dashboard.py            → Streamlit UI
robot_description.urdf  → URDF model cho IK
src/
  ├─ sim/zmq_bridge.py          → CoppeliaSim connection
  ├─ vision/hand_tracker.py     → MediaPipe engine
  ├─ kinematics/ik_solver.py    → IK solver (ikpy)
  └─ utils/
      ├─ workspace_mapper.py    → Camera ↔ Robot coordinate transform
      ├─ filters.py            → OneEuroFilter
      ├─ state_machine.py      → Gesture detection FSM
      └─ trajectory_manager.py → Recording/Playback
```

---

## 1. Môi trường Ảo (Virtual Environment)

- **Venv đang hoạt động tốt:** `venv_robot`
- **Venv bị lỗi:** `venv` (thiếu thư mục Scripts, không dùng được).
- **Lưu ý cài package:** Pip bản cũ có thể bị lỗi khi cài `requirements.txt`. Cần nâng cấp pip lên bản 26.x trở lên bằng lệnh:
  ```cmd
  venv_robot\Scripts\python.exe -m pip install --upgrade pip
  ```
- **Cách cài đặt toàn bộ component:**
  ```cmd
  venv_robot\Scripts\python.exe -m pip install -r requirements.txt
  ```

---

## 2. Kết nối CoppeliaSim (V-REP)

- **Cổng kết nối mặc định:** `localhost:23000` thông qua ZMQ Remote API.
- **Điều kiện bắt buộc:**
  1. CoppeliaSim **phải đang mở**.
  2. Scene có chứa mô hình Robot phải được load lên.
  3. Quan trọng nhất: **Phải bấm nút ▶ Play (Start simulation)** trong CoppeliaSim trước khi ấn "🚀 Start System" trên Dashboard, nếu không API sẽ báo lỗi mất kết nối.

---

## 3. Quản lý Tên khớp Robot (Joint Names)

- **Định dạng bắt buộc:** CoppeliaSim API mới yêu cầu tên của các thành phần trong scene phải có dấu gạch chéo `/` ở đầu (đây là định dạng đường dẫn - path format).
  - ❌ Sai: `Joint_1`, `UR5_joint1`
  - ✅ Đúng: `/Joint_1`, `/UR5/joint1`
- **Mặc định của hệ thống:** Hiện đang để tên chuẩn của UR5 là `/UR5/joint1` đến `/UR5/joint6`.
- **Cách khắc phục nếu tên khớp bị sai:**
  - Hệ thống đã được tích hợp tính năng **Auto-Detect**: Nếu tên mặc định không tìm thấy, hệ thống sẽ tự động quét (scan) toàn bộ cấu trúc vật thể trong scene và lấy danh sách khớp để nạp tự động.
  - Ngoài ra, có thể nhấn nút **🔍 Scan Joints in CoppeliaSim** trong thanh bên của Dashboard để xem và in ra cấu trúc cây hiện tại (để chép cứng vào `main_controller.py` nếu muốn cố định).

---

## 4. Cách Khởi động Hệ thống

### ⚠️ LƯU Ý QUAN TRỌNG: Terminal Windows vs WSL

- **❌ KHÔNG DÙNG:** WSL (Windows Subsystem for Linux) - không thể chạy `.exe` Windows
- **✅ DÙNG:** PowerShell hoặc CMD (Windows native)

### Cách 1: Dùng Script tự động (Dễ nhất) ⭐

**File đã tạo sẵn:**

- `run_dashboard.bat` → Dùng cho CMD
- `run_dashboard.ps1` → Dùng cho PowerShell

**Chạy trực tiếp:**

- CMD: Double-click `run_dashboard.bat`
- PowerShell: `powershell -File run_dashboard.ps1`

### Cách 2: Hướng dẫn chạy thủ công (PowerShell)

1. Bật CoppeliaSim, load scene, bấm ▶ Play
2. Mở **PowerShell** - KHÔNG dùng WSL
3. Di chuyển vào thư mục dự án:
   ```powershell
   cd "c:\Vinhts\No-code Robotic Programming Framework"
   ```
4. Chạy 2 lệnh:
   ```powershell
   .\venv_robot\Scripts\Activate.ps1
   streamlit run dashboard.py
   ```

### Cách 3: Hướng dẫn chạy thủ công (CMD)

```cmd
cd c:\Vinhts\No-code Robotic Programming Framework
venv_robot\Scripts\activate.bat
streamlit run dashboard.py
```

### Kiểm tra trước khi chạy

Chạy script kiểm tra:

```powershell
.\venv_robot\Scripts\python.exe check_components.py
```

### Checklist trước khi chạy:

- [ ] CoppeliaSim đã mở
- [ ] Scene có chứa robot model
- [ ] Đã bấm ▶ Play trong CoppeliaSim
- [ ] Đang dùng PowerShell hoặc CMD (KHÔNG WSL)
- [ ] Thư mục `venv_robot` tồn tại
- [ ] Streamlit đã được cài đặt (check: `venv_robot\Scripts\streamlit.exe --version`)

---

## 5. Khắc phục Lỗi thường gặp

| Lỗi                             | Nguyên nhân                           | Giải pháp                                                                  |
| ------------------------------- | ------------------------------------- | -------------------------------------------------------------------------- |
| `command not found` (streamlit) | Chạy từ WSL hoặc venv không kích hoạt | Dùng PowerShell + `Activate.ps1` trước                                     |
| `ZMQ Connection refused`        | CoppeliaSim chưa mở hoặc chưa Play    | Mở CoppeliaSim, load scene, bấm ▶                                          |
| `MediaPipe import error`        | MediaPipe chưa cài hoặc version sai   | Cài lại: `venv_robot\Scripts\pip install mediapipe==0.10.9`                |
| `Joint names not found`         | Tên joint sai định dạng (thiếu `/`)   | Dùng 🔍 Scan Joints trong Dashboard để lấy tên đúng                        |
| `URDF file not found`           | Đường dẫn file sai                    | Kiểm tra `main_controller.py` - phải dùng path tuyệt đối hoặc cùng thư mục |

---

## 6. Next Steps / Tính năng cần phát triển

### 🟡 Tiềm năng cải tiến:

1. **Real Robot Integration** - Thay CoppeliaSim bằng UR5 thật
2. **Multi-Camera Support** - Đồng bộ nhiều camera
3. **Advanced Gestures** - Thêm gesture recognition (Palm, Thumbs up, etc.)
4. **File Export** - Save trajectory thành YAML / Python script
5. **Visualization 3D** - Thêm 3D viewer (Open3D / PyVista)
6. **Database** - SQLite lưu trữ trajectories dài hạn
