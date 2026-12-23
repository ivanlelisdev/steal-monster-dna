# Verification

## Blender environment pass

Studio loaded the static island in Edit mode. Inspected all five sections, shops and pens. Play produced eight sidebar previews and five guardians. Tested a center run to the gorilla, release, escape, cloning, passive income and treadmill in the initial Blender build. After adding waterfalls, palms and blossoms, reran the five simulated pursuits and walked to the sell pad. Checked the final side rail adjustment visually in Edit mode. Run `lune run tests/island` to compare the saved place with the packed model. Device checks below predate this artwork.

## Earlier Roblox Studio checks

- Opened the local Rojo place and ran Play. Observed the lab spawn, five guardians and HUD. Used simulated keyboard input to hold and release E and directed the humanoid through the gate. Verified DNA cloning, an equipped pet and increasing money. Observed a Spriglet earning $5 per second.
- Tested a failed escape. The server sent the impact and loss notifications. Humanoid.PlatformStand became true and returned to false after recovery.
- Exercised training, a treadmill upgrade, trail purchase and daily claim through the client remote. The repeated daily claim was rejected.
- On the remodeled course a Studio player ran from the center plot to the gorilla, extracted, crossed the red line, cloned and earned money. [The server check](tests/route.luau) uses synthetic sessions to verify all five sections, exclusive ownership and that passing through earlier sections preserves pursuit without paying out. Run once in a disposable server playtest and stop afterward.
- Created 11 synthetic bases and staged a habitat with eight pets and three chambers. The habitat screenshot shows this fixture. The course and plaza screenshots use a staged camera with HUD hidden and a generic lab name. A separate unparented 2048 × 2048 course measured 2048 × 31 × 2048 studs in Studio. Mobile screenshots and device checks predate the remodel.
- Constructed all 46 models, scaled them and invoked seven poses each without errors. This checks compatibility, not the appearance of each frame. Blender produced the editable file, GLB and roster render.
- Inspected desktop HUD, extraction and discovery screenshots. The extraction capture uses a staged camera. In LandscapeSensor mode the initial phone layout overlapped movement and jump. Rechecked after relocating touch menus on iPhone 17 Pro and iPad Pro M5 13-inch presets. Restored the default device and original orientation and quality settings. The bottom extraction panel and animated vial were refined afterward and exercised on desktop.

## Automated checks

- Compiled all Luau sources and built the place with Rojo.
- Game suite covers model references, section boundaries, DNA thresholds, loot ranges, cloning timing, income, duplicate actions, locks, favorites, selling, fusion, all recipes, ten mutations, slot and chamber limits, rebirth, migration and capped offline earnings.
- Profile suite runs the real profile module against a simulated UpdateAsync store. It checks retries, independent players, concurrent locks, snapshot isolation, save/reopen, expired ownership, transient failure and future-version rejection.

## Remaining checks

No live DataStore requests, paid transactions, real multi-client session, physical phone, controller, audio listening test, load test or sustained performance benchmark. The leaderboard is per server. Interface settings are session-only. Music uses a short sequence of pitched built-in sounds. Hybrid traits are authored per recipe. Gameplay pacing and high-tier economy still need player testing.
