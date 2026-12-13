"""Seed a new editor level with the native harbor and editable view cameras."""
from pathlib import Path
import unreal as u
level = '/Game/Coast/Saltmere'
maps = u.EditorLoadingAndSavingUtils
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assert not u.EditorAssetLibrary.does_asset_exist(level), 'Map exists. Open it and use Rebuild Coast to refresh.'
world = maps.new_blank_map(False)
assert world
port = actors.spawn_actor_from_class(u.CoastScene, u.Vector(0,0,0))
port.set_actor_label('Saltmere - Quayside')
actors.spawn_actor_from_class(u.PlayerStart, u.Vector(-1000,100,103))
for label, pos, yaw, pitch in [
    ('Quayside', (-11.6,1.11,1.59),14.82,3.06),
    ('Landing', (1.35,12.7,1.68),28.19,7.69),
    ('Rooftops', (-20,28,11),-44,-7.41),
    ('The Lantern House', (-2.1,-7.22,1.59),-43.95,1.05),
    ('Market', (12.3,1.13,1.62),-150.08,1.42),
    ('Harbor window', (.35,-8.51,1.58),75.88,-.96)]:
    cam=actors.spawn_actor_from_class(u.CameraActor,u.Vector(*(100*t for t in pos)),u.Rotator(roll=0,pitch=pitch,yaw=yaw))
    cam.set_actor_label(label)
    cam.get_component_by_class(u.CameraComponent).set_field_of_view(71.0)
actors.select_nothing()
assert maps.save_map(world,level)
saved = maps.load_map(str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_content_dir()))/'Coast'/'Saltmere.umap'))
assert saved
port = next(a for a in actors.get_all_level_actors() if isinstance(a,u.CoastScene))
count = len(port.get_components_by_class(u.InstancedStaticMeshComponent))
u.log('SALTMERE LEVEL restored '+str(count)+' mesh groups')
assert count==44
assert len(port.get_components_by_class(u.ProceduralMeshComponent))==65
