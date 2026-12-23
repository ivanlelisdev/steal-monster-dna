# Steal Monster DNA

![Grasslands extraction in Studio](assets/Extract.jpg)

## Play locally

Open [StealMonsterDNA.rbxl](StealMonsterDNA.rbxl) in Roblox Studio and press **Play (F5)**. The map, personal labs and interface build at runtime. Edit mode starts with an empty viewport. No asset uploads or plugins are required to play.

1. Select **Train** to jump onto your belt. Walk off when ready. **Lab** returns you home outside a hunt.
2. Run straight across the red line into Grasslands. Approach the gorilla, hold **E**, **RT** or the green touch button, then release after 25%. Higher grades raise the odds of a valuable hatch and make the chase faster. At 150% the chase starts automatically.
3. Run back through the earlier sections and cross the red line into the plaza. Getting caught loses that sample. Open **Clone**, choose the sample and wait eight seconds. The new mutant earns cash automatically if a slot is open.
4. Use **Creatures** to manage your team. Protect favorites before selling or merging. Fusion consumes three matching species, mutations and stages. Hybrid recipes consume both parents and reset evolution. Find recipes in **Index**.
5. Buy the next zone in **Shop**. Rebirth resets money, treadmill tier, speed and territory access. Your collection stays and each rebirth adds 50% to base earnings.

**Y** focuses the menu controls on gamepad. **B** closes a window. Use Settings for music, sounds, shake and visual effects.

[Course](assets/Route.jpg) · [Plaza](assets/Plaza.jpg) · [Staged habitat](assets/Habitat.jpg) · [Discovery](assets/Reveal.jpg) · [Phone](assets/Phone.jpg) · [Tablet](assets/Tablet.jpg) · [Blender roster](assets/Preview.png)

## Development

Rojo 7.8.1 and Lune 0.11.2 were used. From the project root run

```sh
lune run tests/game
lune run tests/profiles
rojo build -o StealMonsterDNA.rbxl
```

Close the place before rebuilding it. For live editing use `rojo serve` with the Studio Rojo plugin. Source lives in [server](server), [client](client) and [shared](shared). Edit [Config](shared/Config.luau) to tune progression, mutation odds, trail modifiers, events and passes. [Layout](shared/Layout.luau) defines one 140 × 600 stud course with five consecutive 120-stud sections. Each guardian accepts one challenger at a time.

Studio runs use fresh temporary profiles. Live servers use DataStoreService with the MonsterLab1 store, session leases, 60-second autosaves and leave/shutdown saves. Offline earnings are 25% of normal income for up to eight hours. No experience was published. Before launching, validate persistence in a private staging experience and test concurrent players. Game passes are disabled with zero IDs. The extra slot and chamber passes currently advance one upgrade within the normal caps. Keep them disabled until maxed-out buyers are handled.

The [reusable map skill](skills/roblox-monster-route/SKILL.md) contains the Route module needed by Rojo. Keep the skills folder in the project. The phone, tablet and discovery previews show the earlier map.

## Art pipeline

[Editable Blender scene](assets/Roster.blend) · [Batch GLB](assets/Roster.glb) · [Generator](assets/build.py)

The scene contains 30 collectible species, five guardians, five hybrids and six scenery or equipment models. A single batch export contains separately named roots. Roblox builds corresponding models from generated part data, with procedural poses and sockets in Models.luau. Studio uses flat part edges. The Blender export has bevels. UI pixel art lives in client/Kit.luau.

To regenerate, use an isolated Python 3.11 environment with `pip install "numpy<2" bpy==4.3.0` and run `python assets/build.py`. This resets the generator's Blender scene and replaces the roster, preview and shared/Parts.luau. Back up hand edits first. Rebuild with Rojo afterward.

See [testing and limitations](TESTING.md).
