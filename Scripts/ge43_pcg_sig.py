import unreal

ta = unreal.PCGAttributePropertyInputSelector()
print("PCGAttributePropertyInputSelector:", [n for n in dir(ta) if not n.startswith("_")])
print("ta.export_text():", ta.export_text())

pf = unreal.PCGPointFilterSettings()
at = pf.get_editor_property("attribute_types")
print("attribute_types:", type(at).__name__, [n for n in dir(at) if not n.startswith("_")])
print("at.export_text():", at.export_text())

e = unreal.PCGMeshSelectorWeightedEntry()
d = e.get_editor_property("descriptor")
print("descriptor.export_text():", d.export_text()[:800])

sp = unreal.PCGGetLandscapeSettings().get_editor_property("sampling_properties")
print("sampling_properties:", type(sp).__name__, sp.export_text())
