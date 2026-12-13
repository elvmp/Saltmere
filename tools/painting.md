# Saltmere • ArmorPaint materials

## Waterfront

The application used for this pass was built from the [official source at fa467bc](https://github.com/armory3d/armory/tree/fa467bc7ae1d71b9dcb4f43a6c5170fc23a7eaaf/paint). The game uses 13 exported PNGs under `Art/Finishes`. It can be built with those files offline.

The editable material graphs live in `PaintKit/Waterfront/<name>/<name>.arm`. Open a project to adjust its fill material or add a new paint layer. The five tileable materials use a full-UV square. The chest uses the imported model's UVs. The shader nodes create grain variation, chalky plaster edges, metal oxidation and waxed wear. These are scripted material layers.

To regenerate these projects in a fresh source copy, set the ARMORPAINT environment variable to an ArmorPaint executable that supports the [script and export options](https://armorpaint.org/manual). Make a copy of any projects with manual edits first. The commands below regenerate their files and exports.

1. Run `python tools/armorpaint.py prepare`.
2. Set ArmorPaint's default layer resolution to 2048 and run `python tools/patina.py Timber Oak Lime Render Weathered`.
3. Use 4096 for `python tools/patina.py Chest`. Restore your previous layer resolution afterwards.
4. Inspect the exported PNGs in each project's `Export` subfolder. Copy the base and ORM files to the corresponding `Art/Finishes` subfolder. Copy the normal as well for the chest. The wall and timber materials retain the original DirectX normals in `Art/Surfaces`.
5. Run `./tools/rebuild.ps1 -Package` to see the result. A file in `Art/Paint/Chest` staged as described below takes precedence over the shared chest finish.

## Optional custom chest

The [Poly Haven chest](https://polyhaven.com/a/treasure_chest) uses the same UVs as the high-detail Unreal mesh. The OBJ has a single material slot. Keep its UVs unchanged.

1. From the project root, run `python tools/armorpaint.py prepare` to recreate this folder. Open **Chest.obj** in ArmorPaint. Keep the existing UVs.
2. Keep the scanned material as a base layer. The maps are **Source_Base.jpg**, **Source_NormalGL.jpg** and **Source_ORM.jpg**. The source tangent normal is OpenGL. The packed red channel contains occlusion, green roughness and blue metallic.
3. Put rubbed timber, salt at the bottom, darkened grain around the straps and wear around the latch on separate layers. Check them under grazing light. Keep the iron and wood distinct. Save the editable project outside the Export folder.
4. In [Export Textures](https://armorpaint.org/manual), use the [Unreal preset](https://github.com/armory3d/armory/blob/main/paint/assets/export_presets/unreal.json), 4096 × 4096, 8-bit PNG and the prefix **Chest**. The three files in **Export** should be **Chest_base.png**, **Chest_nor.png** and **Chest_orm.png**. The Unreal preset already changes the normal to DirectX.
5. Run `python tools/armorpaint.py stage`, then `./tools/rebuild.ps1 -Package -Revision "Chest wear"`. The material binder picks up all three maps together. Renaming `Art/Paint/Chest/paint.json` before rebuilding restores the shared finish. The original GLB is preserved.

Use **7** in the game to inspect the chest. The private Saltmere-PaintKit.zip release asset contains the ready-to-paint OBJ and six editable projects. Experimental overrides stay local. The source snapshot contains the CC0 base and kit generator. Review rights to any external brushes and materials before publishing paint layers.
