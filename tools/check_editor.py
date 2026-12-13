"""Check the prepared UE 5.9 editor archive with UnrealEditor-Cmd and -nullrhi."""
from pathlib import Path
import unreal as u


def verify():
    content = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_content_dir()))
    for name in ("coast", "botany", "reach"):
        layout = content / "Layout" / (name + ".bin")
        if not layout.is_file() or layout.stat().st_size == 0:
            raise RuntimeError(f"Missing layout {name}")

    world = u.EditorLoadingAndSavingUtils.load_map("/Game/Coast/Saltmere")
    if not world:
        raise RuntimeError("Unable to load Saltmere")
    actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    for cls, expected in ((u.CoastScene, 1), (u.CameraActor, 6), (u.PlayerStart, 1)):
        actual = sum(isinstance(actor, cls) for actor in actors)
        if actual != expected:
            raise RuntimeError(f"Expected {expected} {cls.__name__}, found {actual}")

    assets = u.EditorAssetLibrary.list_assets("/Game/Coast", recursive=True, include_folder=False)
    if len(assets) != 728:
        raise RuntimeError(f"Expected 727 assets plus one map, found {len(assets)} entries")
    for path in assets:
        if path != "/Game/Coast/Saltmere.Saltmere" and not u.EditorAssetLibrary.load_asset(path):
            raise RuntimeError(f"Failed to load {path}")
    print("Saltmere archive verified with 727 assets, 3 layouts and 6 view cameras")


verify()
