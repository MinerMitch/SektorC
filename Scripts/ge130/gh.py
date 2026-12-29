
import json
h=json.load(open(r"D:\SektorC\Scripts\ge130\ism_inribbon.json"))
for k,lst in h.items():
    if any(s in k for s in ["Gras","gras","Wild","Bush","Gebuesch","Flicken","Dashes","Schneewall","Pflanz"]):
        print(k)
        for e in lst: print("   ", e, "dz", round(e[3]-e[4],1))
