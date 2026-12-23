# Steal Monster DNA

![Helix Plaza in Studio](assets/Plaza.jpg)

## Play locally

Open [StealMonsterDNA.rbxl](StealMonsterDNA.rbxl) in Roblox Studio and press **Play (F5)**. The Blender environment is visible under Workspace → Island in Edit mode. Guardians, active lab equipment, prompts and HUD appear during Play. No asset uploads or plugins are required to play.

1. Select **Train** to jump onto your belt. Walk off when ready. **Lab** returns you home outside a hunt.
2. Run straight across the red line into Grasslands. Approach the gorilla, hold **E**, **RT** or the green touch button, then release after 25%. Higher grades raise the odds of a valuable hatch and make the chase faster. At 150% the chase starts automatically.
3. Run back through the earlier sections and cross the red line into the plaza. Getting caught loses that sample. Open **Clone**, choose the sample and wait eight seconds. The new mutant earns cash automatically if a slot is open.
4. Use **Creatures** to manage your team. Protect favorites before selling or merging. Fusion consumes three matching species, mutations and stages. Hybrid recipes consume both parents and reset evolution. Find recipes in **Index**.
5. All five biomes are free from spawn. Try any guardian at any speed. Rebirth resets money, treadmill tier and speed. Your collection stays and each rebirth adds 50% to base earnings.

**Y** focuses the menu controls on gamepad. **B** closes a window. Use Settings for music, sounds, shake and visual effects.

[Course](assets/Route.jpg) · [Plaza](assets/Plaza.jpg) · [Research pens](assets/Habitat.jpg) · [Discovery](assets/Reveal.jpg) · [Phone](assets/Phone.jpg) · [Tablet](assets/Tablet.jpg) · [Blender roster](assets/Preview.png)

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

[Editable Blender scene](assets/Roster.blend) · [Batch GLB](assets/Roster.glb) · [Generator](assets/build.py)

The scene contains 30 collectible species, five guardians, five hybrids and six scenery or equipment models. A single batch export contains separately named roots. Roblox builds corresponding models from generated part data, with procedural poses and sockets in Models.luau. Studio uses flat part edges. The Blender export has bevels. The HUD renders 3D miniatures from client/Icons.luau.

To regenerate, use an isolated Python 3.11 environment with `pip install "numpy<2" bpy==4.3.0` and run `python assets/build.py`. This resets the generator's Blender scene and replaces the roster, preview and shared/Parts.luau. Back up hand edits first. Rebuild with Rojo afterward.

See [testing and limitations](TESTING.md).

[Mutant concept sheets and modular build guide](assets/concepts/README.md)
