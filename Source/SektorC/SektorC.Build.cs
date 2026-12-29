using UnrealBuildTool;

public class SektorC : ModuleRules
{
	public SektorC(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"ChaosVehicles",
			"RenderCore",
			"RHI",
			"AnimGraphRuntime",
			"Slate",
			"SlateCore"
		});
	}
}
