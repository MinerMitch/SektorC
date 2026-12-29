from PIL import Image
import glob, os
S = "D:/SektorC/Screenshots/ge130"
fs = glob.glob(S + "/h3/*.png") + glob.glob(S + "/route/*.png")
fs += [S + "/" + n for n in ["before_01_viewport.png", "before_02_kreuzung_wittgensdorfer.png", "b2_viewport.png", "b2_kreuzung.png"]]
os.makedirs("C:/Users/heini/ge130_shots", exist_ok=True)
for f in fs:
    Image.open(f).convert("RGB").resize((1280, 720)).save("C:/Users/heini/ge130_shots/" + os.path.basename(f).replace(".png", ".jpg"), quality=85)
print(len(fs))
