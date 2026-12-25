# Steal Monster DNA

![Mutopia in Studio](assets/Plaza.jpg)

## Play locally

Open [StealMonsterDNA.rbxl](StealMonsterDNA.rbxl) in Roblox Studio and press **Play (F5)**. The Blender environment is visible under Workspace → Island in Edit mode. Guardians, active lab equipment, prompts and HUD appear during Play. No asset uploads or plugins are required to play.

1. Select **Train** to jump onto your belt. Walk off when ready. **Lab** returns you home outside a hunt.
2. Run straight across the red line into Grasslands. Approach the gorilla and press **E**, **RT** or **Extract DNA**. Click, tap or press E/RT again on gold for 100% DNA. Run with **Q/B** or push with **E/RT** up to three times. Gold adds 50 points, red costs up to 10 and starts the chase. At 200% you run automatically. Each choice times out after four seconds. At 100% or higher the two lowest species in that biome cannot roll. The displayed odds multiplier compares the rarest species with a 25% sample.
3. Run back through the earlier sections and cross the red line into the plaza. Getting caught loses that sample. Open **Clone**, choose the sample and wait eight seconds. The new mutant earns cash automatically if a slot is open.
4. Use **Creatures** to manage your team. Protect favorites before selling or merging. Fusion consumes three matching species, mutations and stages. Hybrid recipes consume both parents and reset evolution. Find recipes in **Index**.
5. All five biomes are free from spawn. Try any guardian at any speed. Rebirth resets money, treadmill tier and speed. Your collection stays and each rebirth adds 50% to base earnings.

**Y** focuses the menu controls on gamepad. **B** closes a window. Use Settings for music, sounds, shake and visual effects.

[Course](assets/Route.jpg) · [Plaza](assets/Plaza.jpg) · [Research pens](assets/Habitat.jpg) · [Discovery](assets/Reveal.jpg) · [Phone](assets/Phone.jpg) · [Tablet](assets/Tablet.jpg) · [Blender roster](assets/Mutants.png)

## Development

Rojo 7.8.1 and Lune 0.11.2 were used. From the project root run

```sh
lune run tests/game
lune run tests/profiles
lune run tests/island
rojo build -o StealMonsterDNA.rbxl
```

Close the place before rebuilding it. For live editing use `rojo serve` with the Studio Rojo plugin. Source lives in [server](server), [client](client) and [shared](shared). Edit [Config](shared/Config.luau) to tune progression, mutation odds, trail modifiers, events and passes. [Layout](shared/Layout.luau) defines one 140 × 600 stud course with five consecutive 120-stud sections. Each guardian accepts one challenger at a time.

Studio runs use fresh temporary profiles. Live servers use DataStoreService with the MonsterLab1 store, session leases, 60-second autosaves and leave/shutdown saves. Offline earnings are 25% of normal income for up to eight hours. No experience was published. Before launching, validate persistence in a private staging experience and test concurrent players. Game passes are disabled with zero IDs. The extra slot and chamber passes currently advance one upgrade within the normal caps. Keep them disabled until maxed-out buyers are handled.

The [reusable map skill](skills/roblox-monster-route/SKILL.md) contains the Route module needed by Rojo. Keep the skills folder in the project. The phone, tablet and discovery previews show the earlier map.

## Environment

[Blender source](assets/Island.blend) · [Studio model](assets/Island.rbxm) · [Blender render](assets/BlenderMarket.png) · [Market](assets/Market.jpg) · [HUD](assets/HUD.jpg)

[Grasslands](assets/Grasslands.jpg) · [Tundra](assets/Tundra.jpg) · [Volcano](assets/Volcano.jpg) · [Wasteland](assets/Wasteland.jpg)

Use Blender 4.3 to edit the map. Each collection represents a shop, habitat row, plaza, orchard or section. Keep collection names, geometry tags and material suffixes. Duplicate an existing piece to add props. With Lune on PATH and the Python environment below, run `python assets/island.py --repack` to export saved object transforms and colors to native Roblox shapes. Rebuild with Rojo. Mesh vertex edits, bevels and modifiers do not transfer. Studio uses built-in stud surfaces.

Running `python assets/island.py --render` regenerates the whole scene from grounds.py, shops.py and biomes.py and overwrites the blend file. Back up manual changes first. Keep course dimensions and plot locations aligned with Layout and World.

## Creature art pipeline

[Blender roster](assets/Mutants.blend) · [GLB](assets/Mutants.glb) · [Full render](assets/Mutants.png) · [Blender trio](assets/Trio.png) · [Studio viewport test](assets/StudioTrio.jpg)

The 40 species use modular Blender meshes. Each root has a numeric `species` property matching the gameplay ID. Keep those IDs and the child pivot names when editing. The display layout and root rotation are ignored by the game exporter. Materials use six-digit hex names for vertex colors.

To export saved edits, use an isolated Python 3.11 environment with `pip install "numpy<2" bpy==4.3.0`. Run `python assets/pack_mutants.py` and then `rojo build -o StealMonsterDNA.rbxl`. The packer reduces geometry in memory, writes one geometry file per species and leaves the Blender file untouched. Run [the client check](tests/sculpt.luau) in Studio during Play.

To regenerate the original art from code, run `python assets/trio.py` and `python assets/mutants.py` before packing. These overwrite the corresponding Blender scenes, renders and GLBs. Back up any hand edits first.

Roblox builds fixed-size meshes on the client and reuses templates. Published experiences need [Mesh / Image APIs enabled](https://create.roblox.com/docs/reference/engine/classes/EditableMesh). If access or device memory is unavailable, the legacy part rig remains visible. The legacy [generator](assets/build.py) maintains that fallback and six scenery objects.

See [testing and limitations](TESTING.md).

[Mutant concept sheets and modular build guide](assets/concepts/README.md)

## Trail Shop

The [Sprint Cards](assets/TrailShop.jpg) use static illustrations from assets/SprintCards.png and assets/SprintAtlas.png. Run `./assets/pack_trails.ps1` after updating either sheet, then rebuild with Rojo. Prices, stats and ownership controls are live. Published experiences need Mesh / Image APIs enabled for local images. Controls remain available without art.
