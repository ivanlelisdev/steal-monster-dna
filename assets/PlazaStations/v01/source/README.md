# Trails sneaker approval study
From project root in PowerShell with Blood 0.0.28 installed in LocalAppData and bpy 4.3 in monsterbpy, run in a separate Python process.

    $env:PYTHONPATH="$env:TEMP/monsterbpy"
    py -3.11 assets/PlazaStations/v01/source/shoe.py

Regenerates Wing.blend and three transparent review PNGs. Copy manual changes first. Comparison sheet is separate. Scale assumes 0.28 m per stud and 19 stud base. Reference projection uses 519 px per base. Back and depth inferred. Approval stage only. UV, GLB and roof fit pending.

## Plaza station set

Open Plaza.blend in Blender 4.3. The signs use Arial Rounded MT Bold from the Windows Fonts directory. Replace the font path in stations.py if unavailable. Choose the top-level collection by station name. The screen has a second Display UV layer. The Hatch collection contains a local hinge axle. Keep the Preview collection out of gameplay.

Run from the game root after the sneaker step above. These scripts run in isolated processes and replace the generated files. Save manual changes separately.

    $d = 'assets/PlazaStations/v01/source'
    py -3.11 "$d/stations.py"
    py -3.11 "$d/verify.py"
    py -3.11 "$d/stations.py" views
    py -3.11 "$d/stations.py" proof
    python "$d/passes.py"
    python "$d/comparison.py"

The last two use Pillow. Comparison expects the two supplied PNGs with original clipboard filenames in TEMP. The original images are not required to build the models. The two lineup cameras use the project spacing. Transparent PNGs are intended for compositing. Navy signs, screen and other parts use portable material values, with no external images. One UV set per mesh plus the display projection. UV islands are per part, not a shared atlas.

Each review GLB excludes floating lettering and simulated leaderboard entries. The master retains them as editable text. Verification compares the evaluated Blender and fresh glTF import bounds, triangles, object origins, names and material names, tests normal length and checks UV presence. It does not certify chart distortion, runtime performance, shader equivalence or collision. No Roblox files are generated.

### Review observations

| Station | Corrections after camera tests | Remaining visual difference |
|---|---|---|
| Trails | Lowered vendor, cleared stripes of crossbar, reduced white clipping | Roof sides project straighter and wing sits slightly higher |
| Leaderboard | Adjusted header width, reduced specular wash, tuned gold exposure | Spacing and names are illustrative |
| Hybrids | Lowered canisters, fitted sockets, added bolt seats | Caps sit further outward and lens reflection is simpler |
| Fusion | Seated bolts, added top block, reduced ring glare | Core glow has a tighter edge |
| Sell | Added rear supports, fitted rafters, raised lettering | Deeper side posts and a slightly shorter vendor |

The 50% overlay is a visual check. No claim of uniform 3% agreement. Material colors and emission are constants so no texture baking is necessary. The portable GLBs are uncompressed. Optional Draco library unavailable. Test and optimize the review geometry separately before any mobile deployment.

### Roblox runtime

Run py -3.11 "$d/pack_game.py" with the same bpy setup whenever Plaza.blend changes. Build the place with Rojo. The client creates reduced meshes via Shared.PackedMesh using per-face color and split normals. Cyan emitters use Neon. The island contains a native fallback, which remains visible until each replacement is complete. Server-owned labels, prompts and server money rankings stay independent of mesh memory. Test in Play using tests/plaza.luau.
