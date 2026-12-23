# Roblox game development in Steal Monster DNA

Use both [Scenario's Roblox skills](https://github.com/scenario-labs/skills/tree/main/skills/game-engines/roblox) and [Roblox's official Studio guidance](https://github.com/Roblox/roblox-studio-agent-plugin) for every Roblox game development task, including planning, offline Luau and Rojo work, art, debugging, reviews and playtests. Resolve local skills under `$CODEX_HOME/skills` (default `~/.codex/skills`).

1. Read `scenario-roblox-expert/SKILL.md` first. Before each stage, read and apply each matching `scenario-roblox-<topic>/SKILL.md`. Topics include architecture, luau, gameplay, networking, data, monetization, tooling, performance, environment, assets, animation, ui and vfx-audio. For Scenario asset generation also read `scenario/SKILL.md`. Use the available Windows tools here for procedures written for macOS.
2. Call `list_roblox_studios` and identify the intended place. In a connected session call `list_roblox_skills` and load the applicable built-in skills with `get_roblox_skill` before implementation. Use `roblox-get-started/SKILL.md` for missing or broken connections. If Studio is unavailable, continue offline checks and say which Studio checks remain.
3. Test changes in play mode and check Output. Review motion and VFX over time at gameplay speed, including turns, stops and restarts. For trails, compare the static shop preview against the moving in-game effect. A still image alone cannot verify motion.

4. Before finishing each task, close every Roblox Studio window opened or used for that task. Never use the Computer Use skill or GUI automation for cleanup. Track the relevant process IDs, stop playtests through Studio MCP, and preserve unsaved work. On Windows, call PowerShell `(Get-Process -Id $studioPid).CloseMainWindow()` for each verified Studio process and confirm it exits. MCP `close_place` alone leaves the start window open. Never force-quit or discard edits. If a save prompt blocks closure, report which window remains open.

# Blender work in Steal Monster DNA

Use the [EL4CTEO Blender skills](https://github.com/EL4CTEO/blender-skills). Read `$CODEX_HOME/skills/blender-core/SKILL.md` first (default path `~/.codex/skills`). Read the matching sibling SKILL.md before each stage.

- For creature design use blender-sculpting and blender-stylized-npr. Inspect assets/concepts/Collectors.png and Guardians.png. Match the outline, stance, face and identifying features from the same angle before adding studs. Check each species at icon scale.
- For motion use blender-character-rigging and blender-animation. Preserve species IDs, limb pivots, accessory sockets and the pose contract in shared/Models.luau. Check ground contact during a stride.
- Use blender-asset-qa and blender-export-pipelines. Inspect a real render, reopen the saved scene, reimport the delivery and compare scale, materials, triangle counts and module names. Record failed checks and untested behavior.
- Work in a separate file for new meshes. Never reset a live user scene. Check Blender version before using 5.x helpers with the repository's bpy 4.3 environment. Keep editable sources and export files separate.
- assets/build.py overwrites the legacy roster and shared/Parts.luau. Keep custom geometry out of that generator. A .blend or GLB alone does not update Roblox. Verify mesh delivery in Studio, including inventory thumbnails, roaming, extraction and pursuit, before reporting in-game completion. Keep existing playable assets available until their replacements work.
