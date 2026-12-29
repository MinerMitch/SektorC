import unreal
L = unreal.BlueprintEditorLibrary
a = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
print("graphs", [str(g) for g in L.list_graph_names(a)])
g = L.find_graph(a, "AnimGraph")
print("graph", g)
try:
    nodes = g.get_editor_property("nodes")
    print("nodes", len(nodes))
    for n in nodes:
        print(" ", n.get_class().get_name(), "|", str(L.get_node_title(n)).replace("\n"," "), "|", repr(L.get_node_comment(n)))
except Exception as e:
    print("nodes err", e)
