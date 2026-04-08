"""
scan_joints.py — Liệt kê tất cả JOINT trong CoppeliaSim scene đang chạy.
Chạy: venv_robot\Scripts\python.exe scan_joints.py
"""
from coppeliasim_zmqremoteapi_client import RemoteAPIClient

print("Kết nối CoppeliaSim tại localhost:23000...")
try:
    client = RemoteAPIClient('localhost', 23000)
    sim = client.getObject('sim')
    ver = sim.getInt32Param(sim.intparam_program_version)
    print(f"✅ Đã kết nối! CoppeliaSim version: {ver}\n")
except Exception as e:
    print(f"❌ Lỗi kết nối: {e}")
    print("   → Hãy mở CoppeliaSim và bấm Play (▶).")
    exit(1)

print("=" * 60)
print("  PHƯƠNG PHÁP 1: getObjectsInTree (lấy TẤT CẢ joint)")
print("=" * 60)

found_joints = []
try:
    # sim.handle_scene = -1 = root of scene tree
    # sim.object_joint_type = joint objects only
    handles = sim.getObjectsInTree(sim.handle_scene, sim.object_joint_type, 0)
    print(f"Tìm thấy {len(handles)} joint(s):\n")
    for h in handles:
        try:
            alias = sim.getObjectAlias(h, 4)  # 4 = full path
        except:
            alias = sim.getObjectAlias(h, 1)  # 1 = short name
        found_joints.append((h, alias))
        print(f"  handle={h:5d}  path='{alias}'")
except Exception as e:
    print(f"  [Method 1 failed]: {e}")

print()
print("=" * 60)
print("  PHƯƠNG PHÁP 2: Thử đoán tên phổ biến (UR5 defaults)")
print("=" * 60)

# Common UR5 joint names in CoppeliaSim
guesses = [
    '/UR5/joint1', '/UR5/joint2', '/UR5/joint3', '/UR5/joint4', '/UR5/joint5', '/UR5/joint6',
    '/UR5/Joint_1', '/UR5/Joint_2', '/UR5/Joint_3', '/UR5/Joint_4', '/UR5/Joint_5', '/UR5/Joint_6',
    '/joint1', '/joint2', '/joint3', '/joint4', '/joint5', '/joint6',
    '/Joint_1', '/Joint_2', '/Joint_3', '/Joint_4', '/Joint_5', '/Joint_6',
    '/UR5/UR5_joint1', '/UR5/UR5_joint2', '/UR5/UR5_joint3',
]

for name in guesses:
    try:
        h = sim.getObject(name)
        print(f"  ✅ FOUND: '{name}' → handle={h}")
    except:
        pass

print()
if found_joints:
    print("=" * 60)
    print("📋 Copy danh sách này vào main_controller.py:")
    names_list = ', '.join([f"'{alias}'" for _, alias in found_joints])
    print(f"   self.joint_names = [{names_list}]")
    print("=" * 60)
else:
    print("⚠️  Không tìm thấy joint. Kiểm tra CoppeliaSim đang ở trạng thái Play.")
