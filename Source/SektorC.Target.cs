using UnrealBuildTool;
using System.Collections.Generic;

public class SektorCTarget : TargetRules
{
	public SektorCTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new string[] { "SektorC" });
	}
}
