
import urllib.request, urllib.parse, json, os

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

endpoints = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

data = None
for url in endpoints:
    try:
        req = urllib.request.Request(
            url,
            data=urllib.parse.urlencode({"data": query}).encode("utf-8"),
            headers={"User-Agent": "SektorC-GameDev/1.0"}
        )
        with urllib.request.urlopen(req, timeout=50) as r:
            raw = r.read()
            data = json.loads(raw.decode("utf-8"))
            with open(out_path, "wb") as f:
                f.write(raw)
            print("OVERPASS OK:", url, "bytes:", len(raw))
            break
    except Exception as e:
        print("OVERPASS FAIL:", url, e)

if data:
    nodes = {}
    ways = []
    tagged_nodes = []
    for el in data["elements"]:
        if el["type"] == "node":
            nodes[el["id"]] = el
            if "tags" in el:
                tagged_nodes.append(el)
        elif el["type"] == "way":
            ways.append(el)
    bc = {}
    for w in ways:
        b = w.get("tags", {}).get("barrier", "other")
        bc[b] = bc.get(b, 0) + 1
    nc = {}
    for n in tagged_nodes:
        t = n.get("tags", {})
        k = t.get("barrier") or t.get("amenity") or t.get("tourism") or t.get("man_made") or "other"
        nc[k] = nc.get(k, 0) + 1
    print("Ways:", len(ways), bc)
    print("Tagged nodes:", len(tagged_nodes), nc)
    if 631601674 in nodes:
        n = nodes[631601674]
        print("Calib node/631601674:", n["lat"], n["lon"])
    for w in ways:
        if w["id"] == 31065507:
            n0 = nodes[w["nodes"][0]]
            n1 = nodes[w["nodes"][1]]
            print("Calib way/31065507 n0:", n0["lat"], n0["lon"], "n1:", n1["lat"], n1["lon"])

