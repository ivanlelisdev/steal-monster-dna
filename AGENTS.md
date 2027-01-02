# Roblox game development in Steal Monster DNA

## Security and script execution

- Prefer Blender MCP for Blender work and direct file patches for source edits. Run reviewed scripts by file path in a verified environment. Avoid embedding scripts in PowerShell commands, encoded payloads, and temporary dependency installs without user approval.
- On a Defender alert or suspected security block, stop the affected work, report the exact command or file and investigate before resuming. Never retry in fragments or switch launchers to bypass a block. Do not assume a false positive. Resume only after the block is resolved and the user agrees.
- Never disable security protections, add exclusions, allow flagged items or restore quarantined files to finish a task.

## Standing design references

For every Steal Monster DNA development task, including brainstorming, planning, Blender art, implementation, balancing and review, check both project-root PDFs before making design decisions. Read the relevant pages and inspect applicable visual references. Recheck the result against both before finishing.

- [Game design reference](Steal-Monster-DNA-Design-Reference.pdf) covers the core loop, onboarding, economy, honest odds, progression and social play.
- [Creature Battler and Primordial Raids V2](Steal-Monster-DNA-Creature-Battler-and-Primordial-Raids-v2.pdf) covers combat, mastery, raid design, rewards and art direction. Use V2 in preference to the earlier raid PDF. For Primordial production, check pages 13–14 and the individual brief on pages 15–22. Pages 28–29 are historical examples.

Follow newer explicit user decisions where they differ. Keep proposed tuning values distinct from confirmed rules. Flag missing references or unresolved conflicts instead of silently substituting assumptions.

## Development workflow

Use both [Scenario's Roblox skills](https://github.com/scenario-labs/skills/tree/main/skills/game-engines/roblox) and [Roblox's official Studio guidance](https://github.com/Roblox/roblox-studio-agent-plugin) for every Roblox game development task, including planning, offline Luau and Rojo work, art, debugging, reviews and playtests. Resolve local skills under `$CODEX_HOME/skills` (default `~/.codex/skills`).

1. Read `scenario-roblox-expert/SKILL.md` first. Before each stage, read and apply each matching `scenario-roblox-<topic>/SKILL.md`. Topics include architecture, luau, gameplay, networking, data, monetization, tooling, performance, environment, assets, animation, ui and vfx-audio. For Scenario asset generation also read `scenario/SKILL.md`. Use the available Windows tools here for procedures written for macOS.
2. Call `list_roblox_studios` and identify the intended place. In a connected session call `list_roblox_skills` and load the applicable built-in skills with `get_roblox_skill` before implementation. Use `roblox-get-started/SKILL.md` for missing or broken connections. If Studio is unavailable, continue offline checks and say which Studio checks remain.
3. Test changes in play mode and check Output. Review motion and VFX over time at gameplay speed, including turns, stops and restarts. For trails, compare the static shop preview against the moving in-game effect. A still image alone cannot verify motion.

4. Before finishing each task, save and fully exit every Roblox Studio instance opened or used for that task. Track each process ID, start time and place. Never use the Computer Use skill or GUI automation for cleanup.
   - Stop playtests, then call Studio MCP `save_place` in Edit mode for each open task place. Verify the save succeeded before closing. Never publish as part of cleanup. If saving fails or needs a destination, leave the affected instance open and report the blocker.
   - Exit the application directly. Skip `close_place` because it returns to the start screen. On Windows, verify the tracked process identity, call `$proc.CloseMainWindow()` and wait up to 30 seconds with `$proc.WaitForExit(30000)`. If still running, refresh the process, recheck its identity and retry a graceful close.
   - Verify each tracked process has exited, including any instance showing the start screen. An empty Studio MCP list alone is insufficient. Never force-quit or discard edits. Report any remaining process ID and window title.

## GitHub workflow

- After each distinct game change, run the relevant checks, commit it separately and push it to GitHub immediately. This includes fixes, features, UI, models, animations, assets and project documentation. Push each completed change before starting the next one, without waiting for a reminder or batching work at the end of the day.
- Review the diff and stage only files belonging to that change, including required source files, exports and tests. Preserve unrelated work and exclude credentials, temporary logs and backup builds.
- Use `origin/main` unless the user specifies another branch. Verify the remote branch contains the commit before reporting completion and include the commit link in the reply. If a push fails, preserve the local commit, retry safely and report any unresolved blocker. Never force-push.
- Publishing to Roblox requires separate authorization.

## Asset Compatibility Standard

Apply to new and revised mutants, guardians, biomes, buildings, stations, equipment, UI art and assets in every game mode.

- Use uploaded MeshParts and images by default. Keep editable Blender sources, versioned exports and the previous working registry revision together in Git. Record the owner, asset IDs and source revision. Reuse unchanged uploads. Keep the previous IDs available for rollback.
- Preserve saved species, mutation and item IDs. Never reuse an ID for a different asset. Bind art through the shared registry. For the current roster and props, update the manifests in `assets/StaticExports` and regenerate `shared/Static.rbxm` with `lune run assets/static_pack`. Keep biome placement and templates in `shared/Landscape`.
- Compare against the last working version before switching references. Preserve names, scale, orientation, joint hierarchy, Rest transforms, pivots, VFX sockets, collision, interaction anchors and gameplay tags. Update every caller and its tests together when a contract changes. Preserve ownership, equipped state and progression across replacements.
- After static export, run `python assets/bake_mutations.py` with Lune on PATH. Compare `variants.json` hashes against `variant_ids.json` and upload only missing PNGs from `assets/StaticExports/Variants`. Record verified results as `key assetId Approved` (key is filename without extension) in that folder's `results.log`. Run `python assets/register_mutations.py` then `lune run tests/mutation_assets` before switching. Archive the batch logs before rebaking. Keep mutation colors offline and VFX procedural.
- Treat UVs, palettes, textures, mutation masks and portraits as one revision. Regenerate affected variants when these change. Verify protected details such as eyes, teeth and markings, plus mutation colors, materials, names, trails and attachment positions through movement.
- Reserve EditableMesh and EditableImage for genuine runtime deformation or pixel changes. Document the need, share identical results, release unused allocations and test allocation failure. Keep a recognizable uploaded fallback. Avoid preloading the entire catalog. Profile peak memory and repeated mode changes on a low-end device before claiming scalability.
- Before replacing a working asset, run applicable automated checks on a candidate build. Run `lune run tests/static_assets` for the registry and `lune run tests/landscape` for biomes. Extend checks for changed names, pivots, sockets, textures and counts. In Studio Play run applicable client tests including `tests/sculpt.luau`, `tests/mutationLooks.luau` and `tests/plaza.luau`. Verify actual asset delivery, full pens, inventory, reveals, pursuit and mode-specific interactions. Record failures and untested paths. If validation fails, keep the working revision active or restore its registry and matching assets together.

# Hybrid mutant design

Apply this to every hybrid from concept sheets through in-game art. Give each hybrid a distinct species identity with recognizable anatomy from both parents. Use one cohesive palette, roughly 60% dominant color, 30% secondary for anatomy and armor, and 10% accents for eyes, gems, markings and elemental effects. Blend materials and colors naturally across inherited features. Adapt the parents' elemental colors to the new species. For example, Frostbite combines Icefang's body with Pyro Drake's wings and expresses fire as blue frostfire.

# Blender work in Steal Monster DNA

Use the [EL4CTEO Blender skills](https://github.com/EL4CTEO/blender-skills). Read `$CODEX_HOME/skills/blender-core/SKILL.md` first (default path `~/.codex/skills`). Read the matching sibling SKILL.md before each stage.

- For creature design use blender-sculpting and blender-stylized-npr. Inspect assets/concepts/Collectors.png and Guardians.png. Match the outline, stance, face and identifying features from the same angle before adding studs. Check each species at icon scale.
- For hybrids, compare the hybrid and its source creatures side by side on those sheets before modeling and again against the rendered poses. Follow the user's chosen parent for inherited features such as Toxin Shark's face on Abyss Drake.
- For motion use blender-character-rigging and blender-animation. Preserve species IDs, limb pivots, accessory sockets and the pose contract in shared/Models.luau. Check ground contact during a stride.
- Use blender-asset-qa and blender-export-pipelines. Inspect a real render, reopen the saved scene, reimport the delivery and compare scale, materials, triangle counts and module names. Record failed checks and untested behavior.
- Work in a separate file for new meshes. Never reset a live user scene. Check Blender version before using 5.x helpers with the repository's bpy 4.3 environment. Keep editable sources and export files separate.
- assets/build.py overwrites the legacy roster and shared/Parts.luau. Keep custom geometry out of that generator. A .blend or GLB alone does not update Roblox. Verify mesh delivery in Studio, including inventory thumbnails, roaming, extraction and pursuit, before reporting in-game completion. Keep existing playable assets available until their replacements work.
