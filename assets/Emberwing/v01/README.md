# Emberwing • Blender 4.3

Open Emberwing.blend at frame 1. Z is up, forward is −Y. Wingspan is 96 cm. The single skinned mesh uses shared gradient UV strips with intentional overlap, packed color, emission and roughness maps. Keep UVs together when recoloring. The visor is a single continuous sweep weighted to Head.

Key the Emberwing armature property JawOpen from 0 to 1 for the mandibles. The 24 fps demonstration keys that property. Mute its animation curve for manual posing. Use Flare and Fan for the four wings and Crest for the flame. Inspect the strike at 37, tripod gait at 49–73, flight at 83 and recoil at 112. This is a motion check with in-place movement, not authored gameplay clips.

Run build.py final under standalone Blender 4.3 bpy with Pillow and NumPy to regenerate files here. Run verify.py afterward on Windows to compare the reimport with the scene and assemble Sheet.jpg and Motion.jpg. Top is tilted toward the face for readability. No Roblox assets or registry entries are replaced.

## Roblox candidate

Species 10, owner 2638224483, Blender revision a3573c3. Run roblox.py in the same background environment, then candidate.py with Lune on PATH. The 28 rigid sections retain the original 2.761 stud height. The new animation path requires FanLeft. The original ten-part template and its asset IDs remain active until the upload and client checks succeed. The preview atlas uses base color only. Check luminous wings under game lighting before activation.
