using UnrealBuildTool;
public class SaltmereEditorTarget : TargetRules
{
    public SaltmereEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Saltmere");
    }
}
