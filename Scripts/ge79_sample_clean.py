
import unreal, json

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
all_actors = act_sub.get_all_level_actors()

landscape = None
ignore_border = []
for a in all_actors:
    if a.get_actor_label() == "SC_Landscape_Schlossberg":
        landscape = a
    else:
        o, e = a.get_actor_bounds(False)
        # Only ignore actors whose bbox touches the border strip of the core landscape
        if (o.x - e.x < -67000 or o.x + e.x > 67000 or o.y - e.y < -67000 or o.y + e.y > 67000):
            ignore_border.append(a)

o, e = landscape.get_actor_bounds(False)
xmin, ymin = o.x - e.x, o.y - e.y
xmax, ymax = o.x + e.x, o.y + e.y
print(f"Ignoring {len(ignore_border)} border-overlapping non-landscape actors for 100% clean Landscape trace")

def sample_lz(x, y):
    hit = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(x, y, 50000.0),
        unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True,
        ignore_border,
        unreal.DrawDebugTrace.NONE,
        True
    )
    if hit:
        d = hit.to_tuple()
        if d[0] and d[9] == landscape:
            return round(d[5].z, 3)
    return None

step = 200.0
ny = int(round((ymax - ymin) / step)) + 1
nx = int(round((xmax - xmin) / step)) + 1

west  = [[round(min(ymax-10, max(ymin+10, ymin+i*step)), 2), sample_lz(xmin + 10.0, min(ymax-10, max(ymin+10, ymin+i*step)))] for i in range(ny)]
east  = [[round(min(ymax-10, max(ymin+10, ymin+i*step)), 2), sample_lz(xmax - 10.0, min(ymax-10, max(ymin+10, ymin+i*step)))] for i in range(ny)]
north = [[round(min(xmax-10, max(xmin+10, xmin+i*step)), 2), sample_lz(min(xmax-10, max(xmin+10, xmin+i*step)), ymin + 10.0)] for i in range(nx)]

out = {
    "west_x": xmin, "east_x": xmax, "north_y": ymin, "south_y": ymax, "step_cm": step,
    "west": west, "east": east, "north": north
}
with open(r"D:\SektorC\Assets\Erweiterung_NWO\border_heights_clean.json", "w", encoding="utf-8") as f:
    json.dump(out, f)

print("CLEAN COVERAGE:",
      "west=", sum(1 for r in west if r[1] is not None), "/", len(west),
      "east=", sum(1 for r in east if r[1] is not None), "/", len(east),
      "north=", sum(1 for r in north if r[1] is not None), "/", len(north))
