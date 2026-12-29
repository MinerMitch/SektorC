using UnrealBuildTool;
using System.Collections.Generic;

public class SektorCEditorTarget : TargetRules
{
	public SektorCEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new string[] { "SektorC" });
	}
}
