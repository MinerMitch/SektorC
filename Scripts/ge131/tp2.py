import unreal, math, json, os
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
idx=int(int(open("D:/SektorC/Scripts/ge131/idx.txt").read()))
line=json.load(open("D:/SektorC/Scripts/ge130/ribbon_line.json"))
pts=[]
for i in range(len(line)-1):
    a=line[i]; b=line[i+1]
    d=math.hypot(b[0]-a[0], b[1]-a[1]); n=max(1,int(d/2500))
    for k in range(n):
        t=k/n; pts.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t))
pts.append(tuple(line[-1]))
p=pts[idx]; q=pts[min(idx+1,len(pts)-1)]
yaw=math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
pawn.set_actor_location(unreal.Vector(p[0],p[1],p[2]+200), False, True)
pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-6.0, yaw=yaw))
print(idx, pawn.get_class().get_name(), pawn.get_actor_location(), yaw)
