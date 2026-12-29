
import unreal, json, math, os

os.makedirs(r"D:\SektorC\Screenshots\ge68", exist_ok=True)
d = json.load(open(r"D:\SektorC\Scripts\ge68\wall_analysis.json"))

# Pick 3 representative worst-step spots: 1 Stuetzmauer, 1 Mauer_Park, 1 Mauer_Vorgarten
spots = [
    ("before_01_stuetzmauer", d["HISM_Schlossberg_v2_Stuetzmauer"]["top_jumps"][0][4],
     d["HISM_Schlossberg_v2_Stuetzmauer"]["segs"][d["HISM_Schlossberg_v2_Stuetzmauer"]["top_jumps"][0][2]]),
    ("before_02_mauer_park", d["HISM_Schlossberg_v2_Mauer_Park"]["top_jumps"][0][4],
     d["HISM_Schlossberg_v2_Mauer_Park"]["segs"][d["HISM_Schlossberg_v2_Mauer_Park"]["top_jumps"][0][2]]),
    ("before_03_mauer_vorgarten", d["HISM_Schlossberg_v2_Mauer_Vorgarten"]["top_jumps"][0][4],
     d["HISM_Schlossberg_v2_Mauer_Vorgarten"]["segs"][d["HISM_Schlossberg_v2_Mauer_Vorgarten"]["top_jumps"][0][2]]),
]

cam_info = {}
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

for name, pt, seg in spots:
    yaw_rad = math.radians(seg["rot"][1])
    # Side vector perpendicular to wall + slight angle along wall
    nx, ny = -math.sin(yaw_rad), math.cos(yaw_rad)
    fx, fy = math.cos(yaw_rad), math.sin(yaw_rad)
    # Place camera 750 cm to the side and 350 cm along, 320 cm above ground
    cx = pt[0] + nx * 650.0 - fx * 350.0
    cy = pt[1] + ny * 650.0 - fy * 350.0
    cz = pt[2] + 320.0
    target = unreal.Vector(pt[0], pt[1], pt[2] + 100.0)
    cam_loc = unreal.Vector(cx, cy, cz)
    cam_rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target)
    cam_info[name] = {
        "loc": [cam_loc.x, cam_loc.y, cam_loc.z],
        "rot": [cam_rot.pitch, cam_rot.yaw, cam_rot.roll],
        "target": [target.x, target.y, target.z],
    }

with open(r"D:\SektorC\Scripts\ge68\shot_cams.json", "w") as f:
    json.dump(cam_info, f, indent=2)

# Take 1st before shot to verify camera framing
first = list(cam_info.items())[0]
c = first[1]
ues.set_level_viewport_camera_info(unreal.Vector(*c["loc"]), unreal.Rotator(c["rot"][2], c["rot"][0], c["rot"][1]))
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge68\before_01_stuetzmauer.png")
print("SAVED shot_cams.json and requested before_01_stuetzmauer.png")
