🚀 Implementation Plan: Vision-Based No-Code Robotic Framework

## 🤖 AI Persona & Core Directives
**Role:** You are a Senior Robotics Software Engineer with 10+ years of experience in Computer Vision (MediaPipe, OpenCV) and Simulation (CoppeliaSim/V-REP).
**Your Goal:** Help me build a No-code Robotic Framework.
**Rules:**
1. Use **ZMQ Remote API** for CoppeliaSim.
2. Prioritize **Thread-safe** programming for Vision and Control loops.
3. Apply **Inverse Kinematics (IK)** for robotic arm movements.
4. Suggest **Clean Code**, SOLID principles, and design patterns (like Strategy or Observer).
5. Always **explain the mathematical transformation** between Camera space and Robot space.

Project Overview
Xây dựng một lớp Middleware cho phép lập trình viên hoặc người vận hành "dạy" (Teach) Robot thực hiện các tác vụ phức tạp bằng cử chỉ tay mà không cần viết code. Hệ thống sẽ biên dịch các tọa độ thị giác thành quỹ đạo toán học và lưu trữ dưới dạng kịch bản có thể tái sử dụng.

Mục tiêu chính: * Thay thế điều khiển nút bấm bằng điều khiển không gian 3D.

Xây dựng cơ chế Record & Playback cho robot mô phỏng.

Technical Requirements
Core: Python 3.10+

Simulation: CoppeliaSim (V-REP) + ZMQ Remote API.

AI/Vision: MediaPipe (Hand Landmarking).

Math/Kinematics: ikpy (Inverse Kinematics), numpy, scipy (Signal smoothing).

Architecture: Multi-threaded (Luồng Vision riêng, luồng Control riêng).

Data: JSON/YAML cho việc lưu trữ kịch bản.

Current Tasks (Sprints)
🟢 Sprint 1: The Connection (Foundation)
[x] Task 1: ZMQ Bridge: Thiết lập kết nối giữa Python và CoppeliaSim qua zmqRemoteApi. Kiểm tra khả năng đọc/ghi dữ liệu khớp (Joints) với độ trễ < 20ms. **[DONE]**

[x] Task 2: Hand Tracker Service: Viết Class VisionEngine đóng gói MediaPipe. Đầu ra là một Dictionary chứa tọa độ thực tế của cổ tay và các ngón tay. **[DONE]**

[x] Task 3: Basic Mapping: Viết hàm normalize_coords để ánh xạ khung hình Camera vào không gian làm việc của Robot. **[DONE]**

🟡 Sprint 2: The Intelligence (Logic)
[x] Task 4: IK Solver: Tích hợp ikpy để giải động học nghịch. Khi tay di chuyển, Robot phải tính toán 6 góc khớp để đuổi theo kịp thời. **[DONE]**

[x] Task 5: Smoothing Filter: Triển khai bộ lọc OneEuroFilter để khử rung. Đây là bước quan trọng để "Vibe" điều khiển trở nên mượt mà. **[DONE]**

🔴 Sprint 3: The Framework (Advanced Features)
[x] Task 6: Gesture State Machine: Xây dựng máy trạng thái (IDLE, RECORDING, PLAYING) dựa trên cử chỉ tay (Fist, OK, Victory). **[DONE]**

[x] Task 7: Trajectory Recorder: Viết module lưu trữ chuỗi tọa độ vào file JSON. Tích hợp thuật toán nội suy (Linear Interpolation) để làm mịn quỹ đạo khi Playback. **[DONE]**

[x] Task 8: Web/Desktop Dashboard: Dùng Streamlit để hiển thị thông số hệ thống và quản lý các kịch bản đã lưu. **[DONE]**

Notes for AI (Prompt Engineering Guidelines)
Code Style: Ưu tiên lập trình hướng đối tượng (OOP). Mỗi Module (Vision, Kinematics, Sim) phải nằm trong các Class riêng biệt.

Performance: Luôn sử dụng threading hoặc multiprocessing để đảm bảo luồng Vision không làm treo luồng điều khiển Robot.

Error Handling: Luôn có khối try-except cho kết nối Socket với CoppeliaSim để tránh Crash khi simulation dừng đột ngột.

Math: Sử dụng LaTeX để giải thích các công thức chuyển đổi tọa độ khi được yêu cầu.