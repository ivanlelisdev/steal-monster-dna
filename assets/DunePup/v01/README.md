# Dune Pup · species 7

Open DunePup.blend in Blender 4.3 or later. The rig faces −Y with Z up and uses metres. Frame 1 is neutral. The armature object's custom property JawOpen runs from 0 (closed) to 1 (happy bark). Key the property to change the mouth. The GLB carries sampled jaw rotations.

The 24 fps action demonstrates the smile at 12, guard at 33, in-place trot at 48–72 and blink at 80. These are rig tests. The trot uses leg translations and is not calibrated to a game movement speed.

The packed color and roughness atlases are also in export. The scene keeps the bevel and weighted normals editable. The export applies both.

Run build.py only in a separate background Blender 4.3 Python environment with NumPy and Pillow. It replaces the generated files in this folder. Run verify.py separately to check exported jaw motion. The human silhouette is only used in the scale render.

The Roblox export uses ten rigid parts for species 7. Run roblox.py in the same background environment to generate Pet7.glb, the atlas and portrait under assets/StaticExports/DunePup. The head carries the mouth lining, the jaw carries the tongue and the entire brush rotates at the tail root. See import.json for owner, Blender revision and asset IDs. The previous registry is in commit 18e67f5.
