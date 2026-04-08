# 🎥 Camera Performance Tuning Guide

Hướng dẫn này giúp bạn tối ưu hiệu suất camera để Robot không bị đơ/lag.

---

## ⚡ Quick Start (Mặc định tối ưu)

**Nếu bạn đang gặp camera đơ:**

1. Chạy code như bình thường
2. Camera sẽ tự động chạy ở **30 FPS** mà **không vẽ bones**
3. **Kỳ vọng:** Mượt mà, responsive

---

## 🔧 Tuning Parameters

### **Parameter 1: `draw_landmarks`**

**Mục đích:** Hiển thị hand bones trên camera

| Giá trị | Tác dụng | CPU usage | Latency        |
| ------- | -------- | --------- | -------------- |
| `False` | Không vẽ | 40-50%    | **30-50ms** ✅ |
| `True`  | Vẽ bones | 70-80%    | 100-150ms ⚠️   |

**Khuyến nghị:**

- Chế độ sản xuất: `False` (mặc định)
- Chế độ debug: `True` (khi cần xem hand tracking)

---

### **Parameter 2: `target_fps`**

**Mục đích:** Giới hạn frame rate

| Giá trị | Tác dụng        | Mình | Khuyến cáo        |
| ------- | --------------- | ---- | ----------------- |
| 15      | Siêu mượt, chậm | 20%  | Robot lag         |
| **30**  | Bình thường     | 50%  | **✅ Khuyến cáo** |
| 60      | Rất tốc         | 80%  | CPU cao           |
| 120     | Siêu tốc        | 95%+ | **❌ Quá tải**    |

**Khuyến nghị:** Dùng `30` FPS (default)

---

## 📝 Cách sử dụng trong code

### **Main Controller - Vị trí khởi tạo VisionEngine:**

```python
# File: main_controller.py
# Trong hàm __init__():

# TRƯỚC:
self.vision = VisionEngine()

# SAU - Tùy chỉnh:
self.vision = VisionEngine(
    camera_id=0,           # Camera 0 (mặc định)
    draw_landmarks=False,  # Không vẽ bones (tối ưu)
    target_fps=30          # 30 FPS
)
```

---

## 🎯 Test Scenarios

### **Scenario 1: Robot quá đơ**

```python
self.vision = VisionEngine(
    draw_landmarks=False,  # Tắt vẽ
    target_fps=30         # 30 FPS
)
# → Robot phải responsive ngay
```

### **Scenario 2: Camera vẫn chậm trên máy yếu (CPU cấu hình thấp)**

```python
self.vision = VisionEngine(
    draw_landmarks=False,
    target_fps=15         # Giảm xuống 15 FPS
)
# → Tiết kiệm CPU, tuy chậm hơn
```

### **Scenario 3: Debug - cần xem hand tracking**

```python
self.vision = VisionEngine(
    draw_landmarks=True,  # Bật vẽ để xem chi tiết
    target_fps=30
)
# → Xem được bones nhưng lag hơn
```

---

## 📊 Performance Metrics

Dưới đây là một số con số tham khảo:

| Cấu hình                     | draw=False/30fps | draw=True/30fps | Khuyến cáo   |
| ---------------------------- | ---------------- | --------------- | ------------ |
| PC yếu (i3, 4GB RAM)         | ✅ OK            | ⚠️ Lag          | False, 15fps |
| PC bình thường (i5, 8GB RAM) | ✅ Mượt          | ✅ Chấp được    | False, 30fps |
| PC cao cấp (i7+, 16GB RAM)   | ✅ Rất mượt      | ✅ Mượt         | True, 60fps  |

---

## 🔧 Advanced: Frame Skipping

Nếu vẫn chậm, bạn có thể skip frames:

```python
self.vision = VisionEngine(
    draw_landmarks=False,
    target_fps=30,
    frame_skip=1  # Process every 2nd frame (thực tế: 15 fps)
)
```

**frame_skip = 0** → Process mỗi frame (khuyến cáo)
**frame_skip = 1** → Skip 1 frame, process 1 frame (hiệu quả 15 fps)
**frame_skip = 2** → Skip 2 frame, process 1 frame (hiệu quả 10 fps)

---

## 📋 Troubleshooting

### **Camera vẫn đơ dù đã optimize:**

1. ✅ Kiểm tra `draw_landmarks=False`
2. ✅ Cập nhật driver camera
3. ✅ Đóng các ứng dụng khác (zoom, OBS, etc.)
4. ✅ Giả Camera sang USB 3.0 port (nếu laptop)

### **Robot lag gây ảnh hưởng control:**

→ Giảm `target_fps=15` hoặc bắt `frame_skip=1`

### **Cần vẽ hand landmarks để debug:**

→ Bật `draw_landmarks=True` tạm thời

---

## ✅ Checklist After Fix:

- [ ] Camera mở mà không lag
- [ ] Robot quay mịn theo tay
- [ ] Gesture detection hoạt động
- [ ] Không thấy error trong terminal

---
