[CmdletBinding()]
param(
    [string]$EngineRoot=$env:UE_ROOT,
    [switch]$Package,
    [string]$Revision='Waterfront study',
    [switch]$SkipComparison,
    [switch]$Tour
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
if (!$EngineRoot) {
    $EngineRoot = @((Join-Path $HOME 'Epic Games/UE_5.9'),(Join-Path $env:ProgramFiles 'Epic Games/UE_5.9')) |
        Where-Object {Test-Path (Join-Path $_ 'Engine/Build/BatchFiles/Build.bat')} | Select-Object -First 1
}
if(!$EngineRoot){throw 'Set UE_ROOT to the directory containing Engine.'}
$ue=Join-Path $EngineRoot 'Engine'
$project=Join-Path $root 'Saltmere.uproject'
$editor=Join-Path $ue 'Binaries/Win64/UnrealEditor-Cmd.exe'
function Invoke-SaltmereTool([string]$ToolPath,[string[]]$ToolArguments) {
    & $ToolPath @ToolArguments
    if($LASTEXITCODE -ne 0){throw "$ToolPath failed with exit code $LASTEXITCODE"}
}
function Invoke-CoastImport([string]$Name){
    $path=Join-Path $PSScriptRoot "$Name.py"
    Invoke-SaltmereTool $editor @($project,'-run=pythonscript',"-script=$path",'-unattended','-AllowCommandletRendering','-d3d12','-nop4','-NoSound','-nosplash','-stdout','-FullStdOutLogOutput')
}
Push-Location $root
try {
    if (@(Get-ChildItem Art/Models -Filter '*.glb').Count -ne 61 -or @(Get-ChildItem Art/Surfaces -Filter '*.jpg').Count -ne 49) {throw 'Art sources are incomplete.'}
    if (@(Get-ChildItem Art/Finishes/*/*.png).Count -ne 13){throw 'Missing ArmorPaint exports.'}
    New-Item -ItemType Directory -Force -Path 'build' | Out-Null
    Invoke-SaltmereTool 'python' @('tools/coast.py')
    Invoke-SaltmereTool 'python' @('tools/touch.py')
    Invoke-SaltmereTool (Join-Path $ue 'Build/BatchFiles/Build.bat') @('SaltmereEditor','Win64','Development',"-Project=$project",'-WaitMutex','-NoHotReloadFromIDE','-MaxParallelActions=6')
    Invoke-CoastImport 'import_port'
    Invoke-CoastImport 'bind_surfaces'
    Invoke-CoastImport 'skin'
    Invoke-CoastImport 'shore_materials'
    Invoke-CoastImport 'touch_materials'
    if (!(Test-Path 'Content/Coast/Saltmere.umap')){ Invoke-CoastImport 'map' }
    if ($Tour) {
        Invoke-SaltmereTool $editor @($project,'-game','-RenderOffscreen','-CoastTour','-nop4','-nosound','-nosplash','-unattended','-windowed','-ResX=1536','-ResY=864','-ExecCmds=t.MaxFPS 35','-stdout','-FullStdOutLogOutput')
    }
    if ($Package) {
        $dist=Join-Path $root 'build/Coast'
        Invoke-SaltmereTool (Join-Path $ue 'Build/BatchFiles/RunUAT.bat') @('BuildCookRun',"-project=$project",'-noP4','-utf8output','-unattended','-platform=Win64','-clientconfig=Development','-build','-cook','-map=/Engine/Maps/Entry','-stage','-pak','-archive',"-archivedirectory=$dist",'-nocompileeditor','-installed','-unversionedcookedcontent','-UbtArgs=-MaxParallelActions=4')
        if (!$SkipComparison) {
            Invoke-SaltmereTool 'python' @('tools/benchmark.py',$Revision)
        }
    }
} finally { Pop-Location }
