using UnrealBuildTool;
public class SaltmereTarget : TargetRules
{
    public SaltmereTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Saltmere");
    }
}
