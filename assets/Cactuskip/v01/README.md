# Cactuskip • species 9

Open Cactuskip.blend in Blender 4.3 or newer. The character faces −Y with Z up. The resting height is 0.54 m including the ears. The editable coat uses one material, an atlas with individual UV islands, bevels and weighted normals. The linked color and roughness images are packed and also supplied in export.

Frame 1 is neutral. Inspect the smile at 12, blink at 24, guard at 33, airborne pose at 48, call at 64 and recoil at 72. The demonstration returns to neutral at 81. Mute the JawOpen curve before manually setting the armature property between 0 and 1. The cheek corners share weights with the head. Tail and Blossom have separate pivots.

Run build.py in an isolated background Blender 4.3 Python environment with Pillow and NumPy to regenerate the scene, GLB and qa renders. The build uses the project reference in assets/concepts. Run verify.py separately to check reimported jaw angles and animated bounds. The scale silhouette appears only in the render. The hop is an in-place rig test. No Roblox registry changes are included.
