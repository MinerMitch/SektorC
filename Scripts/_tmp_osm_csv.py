
import csv, json, os, urllib.request, urllib.parse
from collections import Counter

csv_path = r"D:\SektorC\Assets\04_Requisiten_v4\platzierung_ue5_koordinaten.csv"
c_mesh = Counter()
c_osm = Counter()
mz_row = None
with open(csv_path, encoding="utf-8-sig") as f:
    r = csv.DictReader(f, delimiter=";")
    for row in r:
        c_mesh[row["mesh"]] += 1
        c_osm[(row["mesh"], row["osm_typ"])] += 1
        if "631601674" in row["osm_id"]:
            mz_row = row
print("CSV MESHES:", dict(c_mesh))
print("CSV WALL/FENCE TYPES:", {k: v for k, v in c_osm.items() if "Mauer" in k[0] or "Zaun" in k[0]})
if mz_row:
    print("CSV MuellerZipper:", mz_row["x_m"], mz_row["y_m"], mz_row["ue_x_cm"], mz_row["ue_y_cm"])

# Fetch OSM from reliable endpoints
os.makedirs(r"D:\SektorC\Assets\Requisiten_Schlossberg_v2", exist_ok=True)
out_path = r"D:\SektorC\Assets\Requisiten_Schlossberg_v2\osm_barriers_props.json"
query = """[out:json][timeout:45];
(
  way(31065507);
  node(631601674);
  way["barrier"~"wall|retaining_wall|fence|hedge|handrail|guard_rail"](50.822,12.905,50.842,12.935);
  node["barrier"="bollard"](50.822,12.905,50.842,12.935);
  node["amenity"~"bench|waste_basket"](50.822,12.905,50.842,12.935);
  node["tourism"="information"](50.822,12.905,50.842,12.935);
  node["man_made"="street_cabinet"](50.822,12.905,50.842,12.935);
);
out body;
>;
out skel qt;"""

for url in [
    "https://overpass.private.coffee/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]:
    try:
        req = urllib.request.Request(
            url,
            data=urllib.parse.urlencode({"data": query}).encode("utf-8"),
            headers={"User-Agent": "SektorC-GameDev/1.0"}
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read()
            data = json.loads(raw.decode("utf-8"))
            with open(out_path, "wb") as f:
                f.write(raw)
            nodes = {el["id"]: el for el in data["elements"] if el["type"] == "node"}
            ways = [el for el in data["elements"] if el["type"] == "way"]
            tn = [el for el in data["elements"] if el["type"] == "node" and "tags" in el]
            bc = Counter(w.get("tags", {}).get("barrier", "other") for w in ways)
            nc = Counter((n["tags"].get("barrier") or n["tags"].get("amenity") or n["tags"].get("tourism") or n["tags"].get("man_made") or "other") for n in tn)
            print("OVERPASS OK:", url, "bytes:", len(raw))
            print("Ways:", len(ways), dict(bc))
            print("TaggedNodes:", len(tn), dict(nc))
            if 631601674 in nodes:
                print("Calib MZ:", nodes[631601674]["lat"], nodes[631601674]["lon"])
            for w in ways:
                if w["id"] == 31065507:
                    n0, n1 = nodes[w["nodes"][0]], nodes[w["nodes"][1]]
                    print("Calib W31:", n0["lat"], n0["lon"], "|", n1["lat"], n1["lon"])
            break
    except Exception as e:
        print("OVERPASS FAIL:", url, e)

