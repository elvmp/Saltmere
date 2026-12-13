# Saltmere asset register

## Included art

These 39 models and 16 material sets come from [Poly Haven](https://polyhaven.com/license) under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Each link leads to the asset page and artist credits. The files under `Art` are the inputs used by the editor import scripts. No website thumbnails, promotional images or HDR sky backgrounds are used in the scene.

| Local model in Art/Models | Source | Use |
| --- | --- | --- |
| `ship_pinnace.glb` | [ship pinnace](https://polyhaven.com/a/ship_pinnace) | Merchant ships |
| `wine_barrel_01.glb` | [wine barrel 01](https://polyhaven.com/a/wine_barrel_01) | Quay and inn |
| `wooden_crate_01.glb` | [wooden crate 01](https://polyhaven.com/a/wooden_crate_01) | Market and cargo |
| `wicker_basket_01.glb` | [wicker basket 01](https://polyhaven.com/a/wicker_basket_01) | Produce baskets |
| `wooden_lantern_01.glb` | [wooden lantern 01](https://polyhaven.com/a/wooden_lantern_01) | Lantern housings |
| `wooden_bucket_01.glb` | [wooden bucket 01](https://polyhaven.com/a/wooden_bucket_01) | Cargo |
| `coast_rocks_02.glb` | [coast rocks 02](https://polyhaven.com/a/coast_rocks_02) | Waterline and arch |
| `coastal_cliff_02.glb` | [coastal cliff 02](https://polyhaven.com/a/coastal_cliff_02) | Headland |
| `fir_sapling.glb` | [fir sapling](https://polyhaven.com/a/fir_sapling) | Trees |
| `jacaranda_tree.glb` | [jacaranda tree](https://polyhaven.com/a/jacaranda_tree) | Street trees |
| `shrub_02.glb` | [shrub 02](https://polyhaven.com/a/shrub_02) | Greenery and tree crowns |
| `wooden_bowl_01.glb` | [wooden bowl 01](https://polyhaven.com/a/wooden_bowl_01) | Place settings |
| `round_wooden_table_01.glb` | [round wooden table 01](https://polyhaven.com/a/round_wooden_table_01) | Inn tables |
| `bar_chair_round_01.glb` | [bar chair round 01](https://polyhaven.com/a/bar_chair_round_01) | Inn stools |
| `modular_wooden_pier.glb` | [modular wooden pier](https://polyhaven.com/a/modular_wooden_pier) | Secondary landing |
| `coast_land_rocks_03.glb` | [coast land rocks 03](https://polyhaven.com/a/coast_land_rocks_03) | Surf line |
| `coastal_cliff_04.glb` | [coastal cliff 04](https://polyhaven.com/a/coastal_cliff_04) | Distant headland |
| `namaqualand_boulder_03.glb` | [namaqualand boulder 03](https://polyhaven.com/a/namaqualand_boulder_03) | Sea arch |
| `namaqualand_cliff_01.glb` | [namaqualand cliff 01](https://polyhaven.com/a/namaqualand_cliff_01) | Headland |
| `boulder_01.glb` | [boulder 01](https://polyhaven.com/a/boulder_01) | Rock outcrops |
| `wine_bottles_01.glb` | [wine bottles 01](https://polyhaven.com/a/wine_bottles_01) | Back bar |
| `jug_01.glb` | [jug 01](https://polyhaven.com/a/jug_01) | Inn and market |
| `brass_pot_01.glb` | [brass pot 01](https://polyhaven.com/a/brass_pot_01) | Counter and shelves |
| `ceramic_vase_03.glb` | [ceramic vase 03](https://polyhaven.com/a/ceramic_vase_03) | Market pottery |
| `food_apple_01.glb` | [food apple 01](https://polyhaven.com/a/food_apple_01) | Fruit baskets |
| `lemon.glb` | [lemon](https://polyhaven.com/a/lemon) | Fruit baskets |
| `food_pomegranate_01.glb` | [food pomegranate 01](https://polyhaven.com/a/food_pomegranate_01) | Fruit baskets |
| `wooden_cutting_board.glb` | [wooden cutting board](https://polyhaven.com/a/wooden_cutting_board) | Counter |
| `wooden_spoon.glb` | [wooden spoon](https://polyhaven.com/a/wooden_spoon) | Counter |
| `vintage_cabinet_01.glb` | [vintage cabinet 01](https://polyhaven.com/a/vintage_cabinet_01) | Inn storage |
| `wooden_ladder.glb` | [wooden ladder](https://polyhaven.com/a/wooden_ladder) | Shopfront |
| `wooden_crate_02.glb` | [wooden crate 02](https://polyhaven.com/a/wooden_crate_02) | Landing cargo |
| `wooden_barrels_01.glb` | [wooden barrels 01](https://polyhaven.com/a/wooden_barrels_01) | Wharf cargo |
| `wicker_basket_02.glb` | [wicker basket 02](https://polyhaven.com/a/wicker_basket_02) | Market and cargo |
| `wooden_broom.glb` | [wooden broom](https://polyhaven.com/a/wooden_broom) | Inn doorway |
| `planter_pot_clay.glb` | [planter pot clay](https://polyhaven.com/a/planter_pot_clay) | Balcony pots |
| `fern_02.glb` | [fern 02](https://polyhaven.com/a/fern_02) | Window boxes |
| `standing_chalkboard_01.glb` | [standing chalkboard 01](https://polyhaven.com/a/standing_chalkboard_01) | Inn entrance |
| `treasure_chest.glb` | [treasure chest](https://polyhaven.com/a/treasure_chest) | Shipping chest |

The baseline models were converted from glTF into GLB with embedded 1K materials. Preparation joins submeshes, selects individual variants, simplifies heavy meshes and repeated fruit, and moves the origin to ground level. The Unreal materials use diffuse, normal and either roughness alone or packed occlusion, roughness and metallic maps. The lantern glass has a separate emissive material. All instances, placements and scales are editable in `tools/coast.py`.

The 13 additional `hi_` files use the same CC0 sources and retain the original geometry of the selected meshes. With these variants and the nine Mint models, the library contains 61 GLBs. The extra files are alternate versions of existing assets. `tools/detail_sources.py` checks the downloads against the provider’s hashes. `tools/prepare.py` converts them from `build/originals` with the additional decimation step disabled.

| Maps | Source names with a `hi_` variant |
| --- | --- |
| 4K | `treasure_chest`, `namaqualand_boulder_03`, `namaqualand_cliff_01`, `boulder_01` |
| 2K | `ship_pinnace`, `coast_land_rocks_03`, `wooden_crate_02`, `wooden_barrels_01`, `wine_barrel_01`, `wooden_lantern_01`, `wicker_basket_01`, `brass_pot_01`, `modular_wooden_pier` |

`tools/armorpaint.py` extracts the high-resolution chest geometry and original maps into an optional local work folder. The source bundle excludes the paint application, custom paint layers and third-party brushes.

The 13 PNGs in `Art/Finishes` were exported through the [ArmorPaint Unreal preset](https://github.com/armory3d/armory/blob/main/paint/assets/export_presets/unreal.json) from material graphs created with `tools/patina.py`. They use the listed CC0 materials and a procedural finish for worn grain, mineral deposits and metal oxidation. The five wall and timber finishes reuse the original tangent normals. The chest has three exported 4K maps. The editable `.arm` projects are generated locally. The source bundle contains the graphs as code and the game-ready PNGs.

| Local prefix in Art/Surfaces | Source | Size |
| --- | --- | --- |
| `Timber` | [weathered brown planks](https://polyhaven.com/a/weathered_brown_planks) | 2K |
| `Pavers` | [cobblestone floor 05](https://polyhaven.com/a/cobblestone_floor_05) | 2K |
| `Cliff` | [cliff side](https://polyhaven.com/a/cliff_side) | 2K |
| `Stone` | [castle wall slates](https://polyhaven.com/a/castle_wall_slates) | 2K |
| `Tile` | [clay roof tiles 02](https://polyhaven.com/a/clay_roof_tiles_02) | 1K |
| `Render` | [grey plaster 02](https://polyhaven.com/a/grey_plaster_02) | 1K |
| `Moss` | [mossy rock](https://polyhaven.com/a/mossy_rock) | 1K |
| `Floor` | [brown planks 08](https://polyhaven.com/a/brown_planks_08) | 1K |
| `Quay` | [cobblestone floor 08](https://polyhaven.com/a/cobblestone_floor_08) | 2K |
| `Weathered` | [worn mossy plasterwall](https://polyhaven.com/a/worn_mossy_plasterwall) | 2K |
| `Masonry` | [old stone wall 02](https://polyhaven.com/a/old_stone_wall_02) | 2K |
| `Linen` | [rough linen](https://polyhaven.com/a/rough_linen) | 1K |
| `Oak` | [medieval wood](https://polyhaven.com/a/medieval_wood) | 2K |
| `Slate` | [grey roof tiles 02](https://polyhaven.com/a/grey_roof_tiles_02) | 1K |
| `Lime` | [plaster stone wall 01](https://polyhaven.com/a/plaster_stone_wall_01) | 2K |
| `Rubble` | [medieval blocks 03](https://polyhaven.com/a/medieval_blocks_03) | 2K |

Each set has three JPEGs. The suffixes `_D`, `_N`, and `_R` indicate diffuse color, DirectX normal, and roughness. The rough linen color map omits two upstream metadata blocks containing workstation paths. Its image data is unchanged. The cobblestone floor also includes a 1K displacement map, `Quay_H.jpg`, used to build the street geometry. The terrain, water surface, streets, buildings, fittings, market tables, produce, lighthouse and sea arch are generated for this project. The sky uses the separately installed Unreal atmosphere and volumetric cloud resources. The original code and generated scene design have no selected release license.

## Port residents and waterfront props

These nine additional GLB models are from Mint. Each linked model page identified the file as CC0 on 13 December 2026. Prepared files have normalized mesh, node, material and texture names and double-sided materials for Unreal. The download and preparation script is `tools/harbor_models.py`. The shipped local sources are sufficient for rebuilding offline.

| Asset | Source |
|---|---|
| `dock_fisher` | [fisherman with fishing net](https://mint.gg/free-3d-models/fisherman-with-fishing-net) |
| `dock_vendor` | [medieval peasant woman](https://mint.gg/free-3d-models/medieval-peasant-woman) |
| `dock_friar` | [medieval monk in brown robe](https://mint.gg/free-3d-models/medieval-monk-in-brown-robe) |
| `dock_handcart` | [medieval wooden cart](https://mint.gg/free-3d-models/medieval-wooden-cart) |
| `dock_palm` | [tropical coconut palm](https://mint.gg/free-3d-models/tropical-coconut-palm) |
| `dock_skiff` | [wooden rowboat](https://mint.gg/free-3d-models/wooden-rowboat) |
| `dock_gull` | [seagull](https://mint.gg/free-3d-models/seagull) |
| `dock_mule` | [donkey cart](https://mint.gg/free-3d-models/donkey-cart) |
| `dock_cask` | [medieval wooden barrel](https://mint.gg/free-3d-models/medieval-wooden-barrel) |

The five residents use three source figures. `tools/residents.py` generates the rest poses, texture tangent frames and regional vertex weights used for breathing and head turns. The flying gulls and four nearby palms use original procedural geometry. The perched gulls and distant palms use the listed assets. `tools/bind_surfaces.py` combines the source maps with fine woven and weathered surfaces for the clothing, handcart and casks. `dock_skiff.glb` is retained for historical comparisons. The five current hulls, fittings and oars are project geometry built by `tools/skiffs.py`.

## Market resident

`Art/Portrait/Marin.glb` is the [Grab3D Human Head](https://grab3d.com/models/anatomy/human-head/) under CC0 1.0, confirmed on its source page and in the embedded metadata. The file is unmodified. `tools/portrait.py` fits the source mesh to the earlier robed figure and reconstructs its tangents. `tools/skin.py` imports the embedded 4K maps and builds the skin material. Hair accents use original strand geometry in `tools/residents.py`.

## Close-focus study

The blade uses [Leaf 001 from ambientCG](https://ambientcg.com/view?id=Leaf001), CC0. The archive includes its 4K colour with alpha, DirectX normal, displacement and roughness maps. The shader adds microscopic variations to the surface.

The scale and profile references for the two fingertips come from [Mint’s Human Hand Model](https://mint.gg/free-3d-models/human-hand-model), CC0. The source GLB is intact. `tools/reach.py` reads the same hand mesh and its embedded colour and normal maps for both hands. It builds the forearms, sleeve cuffs, wrist bands, stems and surrounding foliage in `Content/Layout/reach.bin`. `tools/touch.py` regenerates this file and both extracted images before material import. The planter reuses `planter_pot_clay` and the target leaf uses the existing leaf study geometry. The macro shot uses original geometry with separate cross sections for the index finger and thumb. The widths and depths are rounded estimates adjusted for the pinch pose. The four Derma maps in Art/Macro come from [LivePBR’s Fair Natural Pore Human Epidermis Skin](https://livepbr.com/textures/fair-natural-pore-human-skin/), CC0-1.0. They are the base colour, OpenGL normal, occlusion and roughness PNGs in the 2K download. The Unreal importer reverses the normal map’s green channel. The skin shader samples relief at two different scales and orientations.

Visual references include [a hand on a leaf](https://unsplash.com/photos/hand-touches-a-large-green-leaf-in-nature-GUm1PhetAfE), [vein patterns](https://unsplash.com/photos/close-up-of-a-green-leaf-with-visible-veins-BN0xqiQe5bg) and [microscopy of leaf stomata](https://commons.wikimedia.org/wiki/File:SEM-stomata-UIowa.tif). Those reference photos are not bundled.

The nail study uses [Cornischong’s Lunula 07](https://commons.wikimedia.org/wiki/File:Lunula_07.jpg) and [Kommissar’s Fingernails 2](https://commons.wikimedia.org/wiki/File:Fingernails2.jpg) to compare the direction of surface ridges, the shape of the cuticle and the pale tips. [Emilio Ermini’s leaf micrograph](https://commons.wikimedia.org/wiki/File:Leaf_epithelium,_guard_cells,_stomatal_pore_and_peripheral_chloroplasts.jpg) shows the central opening between two guard cells. The game constructs the relief and colour in local surface coordinates. These photographs remain separate from the game and source archive.

For the skin, [Kevin Dooley’s close-up](https://commons.wikimedia.org/wiki/File:Fingerprints_close-up.jpg) shows fingertip relief in grazing light. [Katsamenis’s optical micrograph](https://commons.wikimedia.org/wiki/File:Fingerprt.jpg) shows pores along the ridges. [Tomas Gunnarsson’s photograph](https://commons.wikimedia.org/wiki/File:Hand_skin_close_up.jpg) shows the crossing folds on the back of a hand. All three are visual references only. The shader generates original patterns. The scale of the ridges was informed by [Sub-surface deformation of individual fingerprint ridges during tactile interactions](https://pmc.ncbi.nlm.nih.gov/articles/PMC12677895/).

[Filipp Romanovski’s daylight photograph](https://unsplash.com/photos/a-person-holding-a-green-leaf-in-their-hand-CgmbPiZaO2Y) is used for visual comparison under the [Unsplash License](https://unsplash.com/license). The optional preview viewer rotates the crop 102 degrees counterclockwise. The full photo and comparison sheets stay outside the source archive, packaged game and texture inputs. The comparison uses a different person, digit and leaf from the Unreal shot. The film photography reference is [Disney’s gallery for The Curse of the Black Pearl](https://pirates.disney.com/the-curse-of-the-black-pearl-gallery).

The skin motion uses an approximate friction model informed by [Delhaye et al., Surface strain measurements of fingertip skin under shearing](https://pmc.ncbi.nlm.nih.gov/articles/PMC4780562/). The original study used a rigid surface. The motion, pressure response and synthetic ridge fields in this flexible leaf scene are artist tuned.

The waterfront adds three Poly Haven CC0 materials. [Palm Tree Bark](https://polyhaven.com/a/palm_tree_bark) and [Rough Wood](https://polyhaven.com/a/rough_wood) provide physical relief. [Metal Plate 02](https://polyhaven.com/a/metal_plate_02) supplies the iron's texture and reflectance. The project keeps the source maps under Art/Harbor. The mesh code adds wear, uneven edges and radial grain, and creates the hemp from separate strands.

## Future acquisitions

* [MakeHuman core assets](https://static.makehumancommunity.org/about/license.html) are a CC0 starting point for editable human faces, body shapes and skins. Check the individual terms for third-party hair, clothing and animations before including them. No MakeHuman character is in the current scene.
* Architectural kits, furniture and characters from [Fab](https://www.fab.com/eula) need a license check per listing. The Standard License restricts redistributing the assets on their own. Keep restricted raw packs out of a public source tree. No Fab packs or MetaHuman files are in this bundle.
* Keep the [Unreal Engine installation and license](https://www.unrealengine.com/eula/unrealengine) separate from the game's source. Review release obligations before distributing a compiled game.

## Maintaining the library

The checked-in GLBs and JPEGs suffice for the normal build. No API connection is needed to reconstruct the environment. The optional acquisition scripts `models.py`, `detail_sources.py` and `surfaces.py` use the Poly Haven API and Python requests. Check [the API terms](https://polyhaven.com/our-api) before refreshing the library. Run them from the project root. `prepare.py` is a Blender background script for converting downloaded model sources under `build/library`. It skips existing GLBs. Always keep an untouched copy when editing a model and update the register and checksums when intentionally replacing an input.
