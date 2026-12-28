# Steal Monster DNA

![Mutopia in Studio](assets/Plaza.jpg)

## Play locally

Open [StealMonsterDNA.rbxl](StealMonsterDNA.rbxl) in Roblox Studio and press **Play (F5)**. The Blender environment is visible under Workspace → Island in Edit mode. Guardians, active lab equipment, prompts and HUD appear during Play. No asset uploads or plugins are required to play.

1. Select **Train** or walk onto your treadmill. Tap its **Upgrade** panel to buy the next tier at the displayed price. Training increases the speed stat only while locked on the belt. Jump to dismount and step off before training again. **Slow** sets movement to 16 for precise positioning. **Lab** returns you home outside a hunt.
2. Cross the red line and tap a fossil, wild DNA pod or DNA manifestation, or use **E** or **RT** nearby. Run after half a second or stay for the four-second spin to build more mutation luck. When extraction ends, your guardian appears 11 studs beyond the specimen along your approach line. The biome popup recommends a speed 25% above the peak chase speed. Meet it at release for up to 3 seconds to start running and up to 1.25 seconds to accelerate. Otherwise pursuit starts after 1.25 seconds (2 during Sleeping Giants).
3. Run back through the earlier sections and cross the red line into the plaza. Getting caught loses that sample. Open **Clone**, choose the sample and wait eight seconds. The new mutant earns cash automatically if a slot is open.
4. Use **Creatures** to manage your team. Protect favorites before selling or merging. Fusion consumes three matching species, mutations and stages. Hybrid recipes consume both parents and reset evolution. Find recipes in **Index**.
5. All five biomes are free from spawn. Collect any specimen at any speed. Rebirth resets money, treadmill tier and speed. Your collection stays and each rebirth adds 50% to base earnings.

**Y** focuses the menu controls on gamepad. **B** closes a window. Use Settings for music, sounds, shake and visual effects.

Treadmill designs [1–8](assets/Treadmills1Detail.png) · [9–16](assets/Treadmills2Detail.png) · [17–24](assets/Treadmills3Detail.png). Sprint starts at +200 speed per second and Eclipse gives +500Qa. The five biome recommendations are 5K, 5M, 5B, 5T and 5Qa. Each 1,000× jump increases physical movement by 60% before softening, from 38 to about 242 studs/s. Beyond 240 studs/s, movement approaches 300 while the stat keeps growing. The plaza spans 400 studs with five 64 × 72 pens per row. Each additional row adds 100 studs of depth.

Run `python assets/pack_treadmills.py` with the Blender environment below and rebuild with Rojo to refresh the V2 machines. The packer reads the three Detail scenes, reduces tessellation in memory, and splits the moving chevrons from the static housings. The client shares meshes per active tier and retains the simple server model if mesh creation fails. Run [the treadmill check](tests/treadmills.luau) in Studio Play near your belt.

[Habitat fences in Studio](assets/FencesStudio.jpg) · Each pen uses Scout, Pulse, Spore, Prism, Apex or Nova for 3–8 active slots respectively. The client builds the perimeter during Play. Empty plots use Scout. If EditableMesh is unavailable, the client draws a simpler color-coded boundary.

To refresh the [Blender fence kit](assets/HabitatFences.blend), run `python assets/pack_fences.py` with the Blender Python environment below, then rebuild the place. The export uses the Post and Span objects at 8-stud spacing. Run [the fence check](tests/fences.luau) on a Studio Play client.

[Course](assets/Route.jpg) · [Plaza](assets/Plaza.jpg) · [Research pens](assets/Habitat.jpg) · [Discovery](assets/Reveal.jpg) · [Phone](assets/Phone.jpg) · [Tablet](assets/Tablet.jpg) · [Blender roster](assets/Mutants.png)

## Development

Rojo 7.8.1 and Lune 0.11.2 were used. From the project root run

```sh
lune run tests/game
lune run tests/profiles
lune run tests/island
rojo build -o StealMonsterDNA.rbxl
```

Close the place before rebuilding it. For live editing use `rojo serve` with the Studio Rojo plugin. Source lives in [server](server), [client](client) and [shared](shared). Edit [Config](shared/Config.luau) to tune progression, mutation odds, trail modifiers, events and passes. [Layout](shared/Layout.luau) defines one 140 × 600 stud course with five consecutive 120-stud sections. Each section has 20 specimen spots. A collected specimen respawns after 12 seconds.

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

To export saved edits, use an isolated Python 3.11 environment with `pip install "numpy<2" bpy==4.3.0 xatlas==0.0.11 zstandard==0.26.0`. Run `python assets/pack_mutants.py` and then `rojo build -o StealMonsterDNA.rbxl`. The packer reduces geometry in memory, writes one geometry file per species and leaves the Blender file untouched. To rebuild a single textured guardian, run `python assets/pack_gorilla.py`, `python assets/pack_colossus.py`, `python assets/pack_frost.py`, `python assets/pack_dragon.py` or `python assets/pack_behemoth.py` before building. Keep the geometry (`31.txt`, `32.txt`, `33.txt`, `34.txt` or `35.txt`), matching Gorilla, Colossus, Frost, Dragon or Behemoth UV file and both texture chunks together because the UVs follow the packed triangle order. Frost Titan uses `assets/FrostTitan.blend` with the beard attached to Jaw and a separate Tongue sharing its pivot. Sand Colossus uses the closed pose in `assets/SandColossus.blend` with a separate Jaw pivot under Head. Giant Gorilla uses `assets/GiantGorillaHero.blend` frames 1 and 20. Preserve the mouth vertex order between poses and keep its pivot aligned with Head. Run [the client check](tests/sculpt.luau) in Studio during Play.

To regenerate the original art from code, run `python assets/trio.py` and `python assets/mutants.py` before packing. These overwrite the corresponding Blender scenes, renders and GLBs. Back up any hand edits first.

Roblox builds fixed-size meshes on the client and reuses templates. Published experiences need [Mesh / Image APIs enabled](https://create.roblox.com/docs/reference/engine/classes/EditableMesh). If access or device memory is unavailable, the legacy part rig remains visible. The legacy [generator](assets/build.py) maintains that fallback and six scenery objects.

See [testing and limitations](TESTING.md).

[Mutant concept sheets and modular build guide](assets/concepts/README.md)

## Trail Shop

The [Sprint Cards](assets/TrailShop.jpg) use static illustrations from assets/SprintCards.png and assets/SprintAtlas.png. Run `./assets/pack_trails.ps1` after updating either sheet, then rebuild with Rojo. Prices, stats and ownership controls are live. Published experiences need Mesh / Image APIs enabled for local images. Controls remain available without art.

## Specimen rarities and mutations

A specimen keeps its displayed rarity through cloning. In ascending order these are Normal, Uncommon, Rare, Epic, Legendary, Mythic, Cosmic, Secret, Divine, Celestial, Ethereal, Astral, Ancient, Primordial, Transcendent, Eternal, Infinity and Singularity.

Species and mutation are rolled when cloning finishes. The biome and sample rank select the species odds, with ranks above the sixth biome tier using the sixth odds table. Luck only affects mutation. 96% of spawns keep the base rank. The other 4% start at Ethereal with a coin flip to advance at each step through Singularity. See the income table below for each rank.

Luck affects only mutation. Starting luck is the biome factor (1, 5, 25, 100, 500) times the DNA rarity factor (1, 1.1, 1.25, 1.5, 2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 250). A server roll selects the growth factor, at least 3× with no configured ceiling. Luck grows exponentially over four seconds. Leaving early banks the current value if you escape.

For new DNA, effective odds weight is the square root of luck. Older DNA retains linear weight. Mutation Storm doubles that weight. The probability of reaching at least mutation tier n (starting at 1) is `weight / (weight + 12 * 3^(n-1))`. The four variants within a tier are equally likely. Clover upgrades are visual milestones, with no guaranteed mutation.

| Tier | Variants |
| --- | --- |
| Common (1.25×) | Big, Mini, Spotted, Mossy |
| Uncommon (1.5×) | Bronze, Silver, Copper, Pearl |
| Rare (2×) | Golden, Jade, Amber, Rosegold |
| Epic (3×) | Frozen, Toxic, Magma, Storm |
| Legendary (4×) | Crystal, Prismatic, Obsidian, Opal |
| Mythic (5×) | Rainbow, Aurora, Phantom, Solar |
| Cosmic (6×) | Lunar, Nebula, Starlight, Comet |
| Secret (8×) | Galaxy, Void, Eclipse, Antimatter |
| Divine (10×) | Glitched, Seraphic, Abyssal, Radiant |
| Celestial (13×) | Supernova, Quasar, Pulsar, Starforged |
| Ethereal (17×) | Spectral, Dreambound, Spiritfire, Mirage |
| Astral (24×) | Chrono, Dark Matter, Cosmic Bloom, Event Horizon |

## Income per second

Use the clone's actual rarity and biome. The Index shows each species at its default rarity. These are reference values at size 1, Normal stage and no mutation. Some biome and rarity combinations are outside the current spawn pool.

| DNA rarity | Grasslands | Desert | Frozen Tundra | Volcano | Radioactive Wasteland |
|---|---:|---:|---:|---:|---:|
| Normal | $5 | $500 | $100,000 | $25,000,000 | $5,000,000,000 |
| Uncommon | $20 | $1,000 | $250,000 | $50,000,000 | $10,000,000,000 |
| Rare | $60 | $3,000 | $500,000 | $100,000,000 | $25,000,000,000 |
| Epic | $180 | $10,000 | $1,500,000 | $250,000,000 | $50,000,000,000 |
| Legendary | $500 | $30,000 | $5,000,000 | $750,000,000 | $100,000,000,000 |
| Mythic | $1,000 | $90,000 | $15,000,000 | $2,500,000,000 | $400,000,000,000 |
| Cosmic | $2,000 | $250,000 | $45,000,000 | $7,500,000,000 | $1,600,000,000,000 |
| Secret | $3,500 | $600,000 | $125,000,000 | $22,000,000,000 | $6,400,000,000,000 |
| Divine | $6,000 | $1,200,000 | $350,000,000 | $65,000,000,000 | $25,000,000,000,000 |
| Celestial | $10,000 | $2,500,000 | $900,000,000 | $180,000,000,000 | $100,000,000,000,000 |
| Ethereal | $15,000 | $5,000,000 | $2,000,000,000 | $500,000,000,000 | $250,000,000,000,000 |
| Astral | $25,000 | $8,000,000 | $3,500,000,000 | $1,000,000,000,000 | $500,000,000,000,000 |
| Ancient | $40,000 | $15,000,000 | $6,000,000,000 | $2,000,000,000,000 | $1,000,000,000,000,000 |
| Primordial | $65,000 | $25,000,000 | $10,000,000,000 | $4,000,000,000,000 | $2,000,000,000,000,000 |
| Transcendent | $100,000 | $45,000,000 | $18,000,000,000 | $8,000,000,000,000 | $4,000,000,000,000,000 |
| Eternal | $175,000 | $80,000,000 | $32,000,000,000 | $15,000,000,000,000 | $7,000,000,000,000,000 |
| Infinity | $300,000 | $140,000,000 | $56,000,000,000 | $28,000,000,000,000 | $13,000,000,000,000,000 |
| Singularity | $500,000 | $250,000,000 | $100,000,000,000 | $50,000,000,000,000 | $25,000,000,000,000,000 |

Multiply by the mutation tier above, evolution stage and size, then round to the nearest dollar. Hybrids use twice the Celestial rate of the later parent biome. Only equipped units earn cash. Rebirths, VIP and Golden Rush apply to the combined team rate.

A Legendary Emberwing earns $30,000/s at size 1. A Golden one earns $60,000/s at that size.


The wallet rounds to two decimal places and uses short-scale suffixes from K through Qag (10^123), then scientific notation. Balances remain numeric. At large balances, differences below roughly 15 significant digits may round away.

Rebirth starts at $1M and rises by 100× per rebirth through $1Sp, then grows quadratically. Treadmill upgrades range from $500 for Rally to $1Qi for Eclipse. Reactor costs $2M and gives +2.5M speed per second. The final lab slot costs $5Qa and the Void trail $25Qa. Selling still pays 15 seconds of the unit's earnings.

Venom Kong (hybrid 36) uses `assets/VenomKong.blend`. Run `python assets/pack_gorilla.py 36` and rebuild the place. Keep `36.txt`, `VenomUV.txt`, `Venom1.txt` and `Venom2.txt` together. Frames 1 and 20 provide the mouth poses. Tail pivots independently from Back.

Abyss Drake (hybrid 37) uses `assets/AbyssDrake.blend`. Run `python assets/pack_abyss.py` and rebuild the place. Keep `37.txt`, `AbyssUV.txt` and all numbered Abyss texture chunks together. The jaw follows frames 10, 20, 27 and 36. Throat follows Head and Venom hangs from Jaw.
