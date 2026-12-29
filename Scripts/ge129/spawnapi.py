import unreal
print([n for n in dir(unreal.GameplayStatics) if "spawn" in n.lower()])
