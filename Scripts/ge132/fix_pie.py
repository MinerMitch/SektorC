s = open("D:/SektorC/Scripts/ge132/pie_shots.py", "r", encoding="utf-8").read()
s = s.replace("if a.is_hidden(): continue", "if a.hidden or a.is_hidden_ed(): continue")
open("D:/SektorC/Scripts/ge132/pie_shots.py", "w", encoding="utf-8").write(s)
