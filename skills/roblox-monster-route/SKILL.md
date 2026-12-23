---
name: roblox-monster-route
description: Build or remodel a straight Roblox monster course with consecutive themed sections, a shared safe line and player habitats. Use for continuous out-and-back pursuit maps in Studio or Rojo.
---

Use scripts/Route.luau as a ModuleScript in ReplicatedStorage. In a Rojo project map the file to ReplicatedStorage.Route or copy it into the project's replicated folder. Keep a single layout shared by the server and client.

Create the layout with Route.new(width, depth, sectionCount, plazaWidth). Width ranges from 64 to 2048 studs. Depth can reach 2048 with at least 64 studs per section. The plaza is extra space behind the finish. Match the course length to walking speed and desired return time. Use 140 by 600 with five sections for a short simulator run.

Call layout.build(parent, palettes, decorate) once on the server. Supply one array of three Color3 values per section in floor, trim, wall order. The optional decorate(section, side, index, position, rng) callback places scenery along the edges. Keep the center unobstructed. Use the project's own assets or original parts.

Place guardians at layout.centers in order. Positions run down negative Z. Build the plaza on positive Z, with shops flanking the opening and personal habitats facing the shared line. layout.zone(position) returns a one-based section, zero in the plaza and -1 outside the route width or depth. Bound the rear of the plaza separately.

Keep pursuit tied to the original guardian across earlier sections. Award only at the safe line. Test a return from the farthest section, a failed escape, and concurrent ownership. Check player spawn sightlines and populated pens in Studio. Use a disposable model to measure large layouts with GetExtentsSize before applying them.
