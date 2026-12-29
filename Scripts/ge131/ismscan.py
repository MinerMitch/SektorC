import unreal, json
import zipfile, struct, ast
class Arr:
    def __init__(s, shape, data, ints): s.shape=shape; s.data=data; s.ints=ints
    def __getitem__(s, i):
        if isinstance(i, tuple):
            r,c=i; return s.data[r*s.shape[1]+c]
        if isinstance(i, slice) or isinstance(i, list):
            idx = range(*i.indices(s.shape[0])) if isinstance(i, slice) else i
            return [s.row(k) for k in idx]
        return s.row(i)
    def row(s, r):
        if len(s.shape)==1: return s.data[r]
        return s.data[r*s.shape[1]:(r+1)*s.shape[1]]
    def __len__(s): return s.shape[0]
def loadnpz(p):
    zf=zipfile.ZipFile(p); out={}
    for n in zf.namelist():
        b=zf.read(n)
        assert b[:6]==b"\x93NUMPY"
        major=b[6]
        if major==1: hl=struct.unpack("<H", b[8:10])[0]; off=10
        else: hl=struct.unpack("<I", b[8:12])[0]; off=12
        h=ast.literal_eval(b[off:off+hl].decode()); off+=hl
        dt=h["descr"]; shape=h["shape"]
        cnt=1
        for x in shape: cnt*=x
        fmt={("<f8","d"),("<i8","q"),("<i4","i"),("<f4","f")}
        ch=[c for d,c in fmt if d==dt][0]
        data=struct.unpack("<"+ch*cnt, b[off:off+cnt*struct.calcsize(ch)])
        out[n[:-4]]=Arr(shape, data, "i" in dt)
    return out
z=loadnpz(r"D:\SektorC\Scripts\ge130\roadverts.npz")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
RV,RT,RM=z["GE118_LeipzigerStr_Asphalt_Ribbon_V"],z["GE118_LeipzigerStr_Asphalt_Ribbon_T"],z["GE118_LeipzigerStr_Asphalt_Ribbon_M"]
cell=400.0
H={}
for ti in range(len(RT)):
    if RM[ti] not in (0,1,2): continue
    p=[RV[k][:2] for k in RT[ti]]
    for i in range(int((min(q[0] for q in p)-150)//cell), int((max(q[0] for q in p)+150)//cell)+1):
        for j in range(int((min(q[1] for q in p)-150)//cell), int((max(q[1] for q in p)+150)//cell)+1):
            H.setdefault((i,j),[]).append(ti)
def bary(ti,x,y):
    a,b,c=[RV[k] for k in RT[ti]]
    den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-9: return None
    u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
    v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
    w=1-u-v
    if u<-0.02 or v<-0.02 or w<-0.02: return None
    return (u*a[2]+v*b[2]+w*c[2], int(RM[ti]))
def rib(x,y):
    out=[]
    for ti in H.get((int(x//cell),int(y//cell)),[]):
        r=bary(ti,x,y)
        if r: out.append(r)
    return out
res={}
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.static_mesh
        n=c.get_instance_count()
        hits=[]
        for i in range(n):
            t=c.get_instance_transform(i, True)
            L=t.translation
            rr=rib(L.x,L.y)
            if rr:
                rz=max(q[0] for q in rr)
                hits.append((i, round(L.x), round(L.y), round(L.z), round(rz), [q[1] for q in rr], round(t.scale3d.x,2), round(t.scale3d.z,2), c.is_visible()))
        if hits:
            key=lb+"|"+c.get_name()+"|"+(m.get_name() if m else "None")
            res[key]=hits
            print(key, "n", n, "hits", len(hits), hits[:4])
# static mesh actors small near ribbon
for a in eas.get_all_level_actors():
    if a.get_class().get_name()!="StaticMeshActor": continue
    lb=a.get_actor_label()
    if lb.startswith(("SM_Gelaende","SM_Strassen","SM_Gebaeude","CRO_","GE118")): continue
    L=a.get_actor_location()
    rr=rib(L.x,L.y)
    if rr:
        print("SMA", lb, round(L.x), round(L.y), round(L.z), [q[1] for q in rr], a.get_component_by_class(unreal.StaticMeshComponent).static_mesh.get_name())
json.dump(res, open(r"D:/SektorC/Scripts/ge131/ismscan.json","w"))
for a in eas.get_all_level_actors():
    if a.get_class().get_name() in ("SceneCapture2D","NiagaraActor"):
        print("MISC", a.get_actor_label(), a.get_class().get_name(), a.get_actor_location())


