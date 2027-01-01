# Base evolution • animated review

V03 is the design baseline. Each V04 scene uses the corresponding V03 file directly. Toggle the Animated effects collection in rendered mode. Frames 1–48 loop at 24 fps. Effects are staged for the front camera and use additive cards. The tube cycles are a visual study independent of game state.

| Level | Effect source |
| --- | --- |
| 01 | Sequential research post lights |
| 02 | Leaf canopy fireflies and lantern light |
| 03 | Amber beacon sweeps and entrance power grilles |
| 04 | Racing light streaks traveling along the rails |
| 05 | Porthole glow and escaping air bubbles |
| 06 | Drifting flakes, ground frost and ice glints |
| 07 | Rising embers, hot seams and magma flow |
| 08 | Pulsing reagent and green vent plumes |
| 09 | Tesla tip corona and current along the rails |
| 10 | Orbiting lights, violet cores and stardust |
| 11 | Gold motes and gemstone flashes |
| 12 | Violet crystal trails, cyan satellites and crown glints |

Motion.mp4 shows three levels per shot in ascending order. It composites isolated animated Blender passes over the V03 renders for fast playback review. PNGs are full Cycles renders of the edited scenes. Occlusion and exposure can differ in the preview.

To rebuild with Blender 5.3.1 and OptiX, preserve sibling v03 and back up manual edits. Run from this folder.

    blender -b --factory-startup --python-exit-code 1 -P effects.py -- 1 2 3 4 5 6 7 8 9 10 11 12
    blender -b --factory-startup --python-exit-code 1 -P verify.py --motion -- 1 2 3 4 5 6 7 8 9 10 11 12
    python review.py

Review requires Pillow, imageio-ffmpeg and Arial Bold. Omit --motion for validation only. No Roblox changes.
