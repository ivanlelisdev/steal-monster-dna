# Blender work in Steal Monster DNA

Use the [EL4CTEO Blender skills](https://github.com/EL4CTEO/blender-skills). Read `$CODEX_HOME/skills/blender-core/SKILL.md` first (default path `~/.codex/skills`). Read the matching sibling SKILL.md before each stage.

- For creature design use blender-sculpting and blender-stylized-npr. Inspect assets/concepts/Collectors.png and Guardians.png. Match the outline, stance, face and identifying features from the same angle before adding studs. Check each species at icon scale.
- For motion use blender-character-rigging and blender-animation. Preserve species IDs, limb pivots, accessory sockets and the pose contract in shared/Models.luau. Check ground contact during a stride.
- Use blender-asset-qa and blender-export-pipelines. Inspect a real render, reopen the saved scene, reimport the delivery and compare scale, materials, triangle counts and module names. Record failed checks and untested behavior.
- Work in a separate file for new meshes. Never reset a live user scene. Check Blender version before using 5.x helpers with the repository's bpy 4.3 environment. Keep editable sources and export files separate.
- assets/build.py overwrites the legacy roster and shared/Parts.luau. Keep custom geometry out of that generator. A .blend or GLB alone does not update Roblox. Verify mesh delivery in Studio, including inventory thumbnails, roaming, extraction and pursuit, before reporting in-game completion. Keep existing playable assets available until their replacements work.
