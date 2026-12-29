import unreal, math, os

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
gw = ues.get_game_world()
print("IN_PIE:", les.is_in_play_in_editor(), "WORLD:", gw.get_name() if gw else None, "TIME:", unreal.GameplayStatics.get_time_seconds(gw) if gw else -1)

# Regression counts in PIE
all_acts = unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor)
traffic = [a for a in all_acts if "TrafficVeh" in a.get_actor_label()]
peds = [a for a in all_acts if "Ped" in a.get_actor_label() or "Citizen" in a.get_actor_label() or "NPC" in a.get_actor_label()]
print(f"PIE ACTORS: total={len(all_acts)}, traffic={len(traffic)}, npc_peds={len(peds)}")

# Material & WorldGrid audit on all visible road/autobahn StaticMeshActors
wg_hits = []
none_hits = []
twosided_hits = []
for a in all_acts:
    if not isinstance(a, unreal.StaticMeshActor): continue
    if a.hidden or a.is_hidden_ed(): continue
    lbl = a.get_actor_label()
    low = lbl.lower()
    if any(k in low for k in ("a4", "a72", "kreuz", "leipzig", "b95", "cro_", "strassen_")):
        smc = a.static_mesh_component
        if not smc: continue
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            if m is None:
                none_hits.append((lbl, i))
            else:
                mn = m.get_name()
                if "WorldGrid" in mn:
                    wg_hits.append((lbl, i, mn))
                try:
                    if m.get_editor_property("two_sided"):
                        twosided_hits.append((lbl, mn))
                except Exception:
                    pass
print(f"AUDIT: WorldGrid={len(wg_hits)}, MissingMat={len(none_hits)}, TwoSidedRoad={len(twosided_hits)}")
if wg_hits: print("  WG:", wg_hits[:5])
if none_hits: print("  NONE:", none_hits[:5])

def trace_road(x, y):
    h = unreal.SystemLibrary.line_trace_single(
        gw, unreal.Vector(x, y, 25000.0), unreal.Vector(x, y, -5000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, [],
        unreal.DrawDebugTrace.NONE, True
    )
    if h and h.to_tuple()[0]:
        t = h.to_tuple()
        return t[4].z, (t[9].get_actor_label() if t[9] else "?")
    return None, None

# Pick exact road coordinates for our 4 PIE driver-view shots:
# 1) A4 uniform A72 texture view: on A4 East of Kreuz looking NE towards AS Chemnitz-Mitte
# 2) Autobahnkreuz A4/A72: on A4 just West of A72 bridge looking East under the A72 bridge + cloverleaf ramps
# 3) AS Chemnitz-Mitte: on A4 just SW of Leipziger Str bridge looking NE under Leipziger Str bridge + ramps
# 4) Leipziger Strasse: on Leipziger Strasse SE of AS Chemnitz-Mitte looking NW toward the A4 bridge & Chemnitz Center
import json
osm = json.load(open("D:/SektorC/Scripts/ge132/osm_terrain_z.json"))

def find_way_pt(ways, tx, ty):
    best = (1e18, None, None)
    for w in ways:
        pts = w["pts_z"]
        for i in range(len(pts)-1):
            x, y, _ = pts[i]
            d = math.hypot(x - tx, y - ty)
            if d < best[0]:
                nx, ny, _ = pts[i+1]
                best = (d, (x, y), (nx - x, ny - y))
    return best[1], best[2]

def unit(dx, dy):
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L

# Shot 2: A4 texture comparison (midway between Kreuz and AS Chemnitz-Mitte, around X=-410000, Y=-125000)
p_a4, d_a4 = find_way_pt(osm["A4"], -410000, -125000)
ux, uy = unit(*d_a4)
if ux < 0: ux, uy = -ux, -uy  # face East/NE

# Shot 3: Autobahnkreuz A4/A72 (on A4 West of bridge ~(-518000, -103000) looking East toward A72 bridge & ramps)
p_kr, d_kr = find_way_pt(osm["A4"], -519000, -103000)
kx_u, ky_u = unit(*d_kr)
if kx_u < 0: kx_u, ky_u = -kx_u, -ky_u

# Shot 4: AS Chemnitz-Mitte (on A4 SW of Leipziger Str bridge ~(-336000, -176000) looking NE toward Leipziger Str bridge & ramps)
p_mi, d_mi = find_way_pt(osm["A4"], -336000, -176000)
mx_u, my_u = unit(*d_mi)
if mx_u < 0: mx_u, my_u = -mx_u, -my_u

# Shot 5: Leipziger Strasse (on Leipziger Str SE of AS Chemnitz-Mitte ~(-275000, -162000) looking NW toward AS Chemnitz-Mitte bridge)
p_lp, d_lp = find_way_pt(osm["Leipziger"], -275000, -162000)
lx_u, ly_u = unit(*d_lp)
if lx_u > 0: lx_u, ly_u = -lx_u, -ly_u  # face NW

# Also find the player car to place in driver-view foreground for authentic PIE gameplay proof!
car = None
for a in all_acts:
    if a.get_actor_label() == "BP_Auto_Salzstrasse37":
        car = a
        break

out_stage = "C:/Users/heini/ge132_stage"
out_perm  = "D:/SektorC/Screenshots/ge132"
os.makedirs(out_stage, exist_ok=True)
os.makedirs(out_perm, exist_ok=True)

rt = unreal.RenderingLibrary.create_render_target2d(gw, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = next(a for a in all_acts if a.get_actor_label() == "GE132_TempPieCam")
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.fov_angle = 78.0

def look_rot(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))

shots = [
    ("02_pie_a4_textur_vergleich.png",       p_a4, (ux, uy),     240.0, 4000.0, 60.0),
    ("03_pie_autobahnkreuz_a4_a72.png",      p_kr, (kx_u, ky_u), 380.0, 14000.0, 320.0),
    ("04_pie_as_chemnitz_mitte_leipziger.png",p_mi, (mx_u, my_u), 380.0, 15000.0, 320.0),
    ("05_pie_leipziger_strasse_verlauf.png", p_lp, (lx_u, ly_u), 280.0, 9000.0, 120.0),
]

for fname, (px, py), (fx, fy), cam_h, look_dist, look_h in shots:
    rz, hit_lbl = trace_road(px, py)
    print(f"SHOT {fname}: pt=({px:.0f},{py:.0f}), road_z={rz}, surface={hit_lbl}")
    if rz is None:
        rz = 2500.0
    # Place player car 8m ahead on road (in PIE only!) so driver perspective shows real vehicle on road surface
    if car:
        cx, cy = px + fx * 750.0, py + fy * 750.0
        cz, _ = trace_road(cx, cy)
        if cz is None: cz = rz
        yaw = math.degrees(math.atan2(fy, fx))
        car.set_actor_location_and_rotation(unreal.Vector(cx, cy, cz + 12.0), unreal.Rotator(0.0, 0.0, yaw), False, True)
    src = (px, py, rz + cam_h)
    dst = (px + fx * look_dist, py + fy * look_dist, rz + look_h)
    cap.set_actor_location_and_rotation(unreal.Vector(*src), look_rot(src, dst), False, True)
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(gw, rt, out_stage, fname)
    unreal.RenderingLibrary.export_render_target(gw, rt, out_perm, fname)

print('CAM_DONE')
print("ALL 4 PIE SHOTS EXPORTED")
