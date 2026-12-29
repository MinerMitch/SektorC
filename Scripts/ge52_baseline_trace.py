
import unreal, json

les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = les.get_editor_world() or les.get_game_world()
print("TRACE_WORLD:", w.get_path_name() if w else None)

pts = json.loads(r'''[
  {
    "kind": "MAT_Dach_Ziegel_Rot",
    "ue_x": -41646.0,
    "ue_y": 1858.7,
    "ue_z": 3552.0,
    "nz": 0.788,
    "area": 8.75
  },
  {
    "kind": "MAT_Dach_Ziegel_Rot",
    "ue_x": -45222.4,
    "ue_y": -29420.3,
    "ue_z": 3004.9,
    "nz": 0.753,
    "area": 18.9
  },
  {
    "kind": "MAT_Dach_Ziegel_Rot",
    "ue_x": -28216.9,
    "ue_y": 16345.6,
    "ue_z": 3520.5,
    "nz": 0.843,
    "area": 42.09
  },
  {
    "kind": "MAT_Dach_Ziegel_Braun",
    "ue_x": -31291.0,
    "ue_y": 9005.5,
    "ue_z": 3709.5,
    "nz": 0.844,
    "area": 47.74
  },
  {
    "kind": "MAT_Dach_Ziegel_Braun",
    "ue_x": -7685.0,
    "ue_y": 47654.5,
    "ue_z": 2190.3,
    "nz": 0.724,
    "area": 6.27
  },
  {
    "kind": "MAT_Dach_Ziegel_Braun",
    "ue_x": -23337.1,
    "ue_y": -49454.3,
    "ue_z": 4065.2,
    "nz": 0.847,
    "area": 3.24
  },
  {
    "kind": "MAT_Dach_Schiefer",
    "ue_x": 7759.3,
    "ue_y": 70193.5,
    "ue_z": 1930.8,
    "nz": 0.903,
    "area": 417.88
  },
  {
    "kind": "MAT_Dach_Schiefer",
    "ue_x": 55852.1,
    "ue_y": 23514.3,
    "ue_z": 1837.2,
    "nz": 0.842,
    "area": 87.83
  },
  {
    "kind": "MAT_Dach_Schiefer",
    "ue_x": -21960.7,
    "ue_y": -36535.3,
    "ue_z": 2300.6,
    "nz": 0.895,
    "area": 6.32
  },
  {
    "kind": "MAT_Dach_Flach_Bitumen",
    "ue_x": -47678.2,
    "ue_y": 51222.7,
    "ue_z": 2571.2,
    "nz": 1.0,
    "area": 17.27
  },
  {
    "kind": "MAT_Dach_Flach_Bitumen",
    "ue_x": 47453.6,
    "ue_y": 54449.9,
    "ue_z": 1150.8,
    "nz": 1.0,
    "area": 5.28
  },
  {
    "kind": "MAT_Dach_Flach_Bitumen",
    "ue_x": 35922.2,
    "ue_y": 15640.5,
    "ue_z": 663.4,
    "nz": 1.0,
    "area": 7.6
  },
  {
    "kind": "MAT_Kamin_Klinker",
    "ue_x": 9148.9,
    "ue_y": 68210.4,
    "ue_z": 2034.2,
    "nz": 1.0,
    "area": 0.18
  },
  {
    "kind": "MAT_Kamin_Klinker",
    "ue_x": 54134.4,
    "ue_y": 10731.4,
    "ue_z": 1666.0,
    "nz": 1.0,
    "area": 0.18
  },
  {
    "kind": "MAT_Kamin_Klinker",
    "ue_x": -28574.2,
    "ue_y": 16598.2,
    "ue_z": 3460.4,
    "nz": 1.0,
    "area": 0.18
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": 10024.0,
    "ue_y": 69348.0,
    "ue_z": 899.2,
    "nz": 1.0,
    "area": 0.36
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": -59782.7,
    "ue_y": 49406.3,
    "ue_z": 772.1,
    "nz": 1.0,
    "area": 0.22
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": 33468.8,
    "ue_y": -5287.3,
    "ue_z": 408.9,
    "nz": 1.0,
    "area": 0.42
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": -40912.2,
    "ue_y": 39822.3,
    "ue_z": 746.1,
    "nz": 1.0,
    "area": 0.21
  },
  {
    "kind": "Stair_Sandstein",
    "ue_x": -28747.9,
    "ue_y": 17048.0,
    "ue_z": 2955.8,
    "nz": 1.0,
    "area": 0.29
  }
]''')

# Also add Schlossschule Freitreppe points! Find SM_Landmark_Schlossschule actor
all_actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)
schule_loc = None
for a in all_actors:
    if "schlossschule" in a.get_actor_label().lower():
        schule_loc = a.get_actor_location()
        print(f"SCHLOSSSCHULE_LOC: ({schule_loc.x:.1f}, {schule_loc.y:.1f}, {schule_loc.z:.1f})")

ksl = unreal.SystemLibrary
hits_ok = 0
max_err = 0.0
for i, p in enumerate(pts):
    x, y, z = p["ue_x"], p["ue_y"], p["ue_z"]
    start = unreal.Vector(x, y, z + 300.0)
    end   = unreal.Vector(x, y, z - 400.0)
    hr = ksl.line_trace_single(
        w, start, end,
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hr:
        # unpack hit result
        hit_loc = hr.to_tuple()[4]
        hit_norm = hr.to_tuple()[6]
        hit_actor = hr.to_tuple()[9]
        err = hit_loc.z - z
        if abs(err) < 5.0:
            hits_ok += 1
        max_err = max(max_err, abs(err))
        aname = hit_actor.get_actor_label() if hit_actor else "None"
        print(f"  [{i:02d}] {p['kind']:22s} expZ={z:7.1f} hitZ={hit_loc.z:7.1f} dZ={err:+6.1f}cm normZ={hit_norm.z:.2f} actor={aname}")
    else:
        print(f"  [{i:02d}] {p['kind']:22s} expZ={z:7.1f} MISS!")

print(f"BASELINE SUMMARY: {hits_ok}/{len(pts)} within 5cm, max_err={max_err:.1f}cm")
