# Eclipse | Icefang × Neon Bat | Blender production prompt

Build Eclipse as one editable, fully dimensional character in Blender. Use the available Blender tools to model, shade, light, render, inspect and correct the actual asset. Follow project AGENTS.md and the installed Blender skills. Check the Blender version first. Work in a separate versioned file. Preserve live scenes, existing game assets, species IDs and generators. Scope is the Blender master and reference renders. Leave Studio and the playable roster unchanged.

## Art direction and evidence

Use the attached ECLIPSE sheet or assets/concepts/Eclipse-Turnaround.png. Compare it side by side with Icefang and Neon Bat in assets/concepts/Collectors.png before modeling and again at final review. Inspect Guardians.png for hybrid styling. Keep Icefang's low predatory feline stance, massive forequarters, angular muzzle and long paired sabers. Inherit Neon Bat's swept wing spars, scalloped membranes and bright geometric glyphs. The face stays feline with small pointed ears. Use the unified dark violet palette of Eclipse throughout.

FRONT ¾ is the hero and decides expression, markings and gesture. FRONT decides lateral spacing, eye tilt, saber length and wing height. SIDE decides torso length, weight distribution and the tail hook. Use REAR ¾ and BACK to place wing roots and haunches. Use TOP for the central crest and shoulder spacing. These drawings differ. Lock one pose and orbit cameras around it. Prioritize the curled side-view tail over the short straight overhead projection. Keep the open angular thigh rune from the hero on both sides even where rear drawings close it into a diamond. Preserve the hero's wing height if the overhead spread disagrees. Never reshape individual views to hide mismatches.

## Blockout and camera calibration

Load cropped reference panels as non-rendering guides. Ignore labels, margins and floor shadows. Start with orthographic cameras. Match the hero with a long lens if needed. Align the paw plane and centerline, then scale uniformly. Use these approximate image landmarks in the 1536 × 1024 sheet, origin upper left. Rescale coordinates for other resolutions.

- FRONT silhouette x 573–933, y 136–474. Center x 754. Wing span about 1.07 times total height including wings. Wing crowns sit about 101 px above the central forehead crest. Keep the white U-shaped gap between the two inner wing shafts.
- FRONT cheek corners near (683,337) and (825,337), nose near (754,341). Front paw centers near x 646 and 863. Each forepaw is about 85 px wide. The head sits down between the shoulders. Leave a visible gap beneath the jaw between the forelegs.
- FRONT saber roots around y 350, tips near (732,439) and (776,439). Exposed saber length is about one quarter of total height. Keep both points about 34 px above the ground. Do not shorten them to ordinary feline canines.
- SIDE silhouette x 1024–1493, y 134–475. Nose near (1036,350), shoulder (1195,326), hip (1315,347), leading paw (1106,455), rear paw (1400,450). Tail bends farthest right near (1493,305), then points back toward the head near (1383,266). Preserve the open white space inside the hook.

Block head, rib cage, pelvis, limbs, wings and tail together. Render flat silhouettes from front, side and hero. Overlay at 50% opacity and fix major deviations before detailing. First check whether the animal looks ready to spring even with every glowing feature turned off.

## Sculpt and construct

1. Build a broad wedge skull with a low swept forehead, short central blade crest, small backward-pointing ears and stepped ridges running toward the neck. Shape broad planar lavender cheek wedges tapering into the jaw. Carve deep sockets under thick glossy pink brow plates converging into a sharp V. Leave a dark eyelid line between each brow and narrow luminous eye. Keep the black triangular nose and short split muzzle projecting beyond the cheeks.

2. Recess a real open mouth with dark wine palate, small lower tongue, gum rims and small incisors. Model exactly two oversized upper sabers, broad at the gums, tapering in elongated slightly curved sections to fine tips. Use a softly faceted cross-section with pale ivory centers, blush edges and a narrow white highlight. Check both side clearance and front spacing against the lower jaw, paws and chest. Keep jaw and teeth separately editable.

3. Shape a compact muscular rib cage flowing into a tucked waist and rounded heavy haunches. Set the head forward and low. Angle the thick forearms down and forward into broad planted paws. Bend the hind legs through distinct knee and hock volumes. Show three blunt violet toe lobes per paw with dark grooves. Check all four soles on one floor plane. Use broad bevels and intentional planar changes at shoulders, elbows and thighs. Avoid sphere chains, detached armor pads, realistic fur and added studs.

4. Build one wing from shaped cross-sections and mirror it. Seat its substantial dark shaft immediately behind the shoulder blade. Sweep it upward into a hooked wrist, then arch a thick tapered leading edge outward to a sharp tip. Branch two tapering spars from the wrist to form three concave membrane bays. Fit curved quad panels between the ribs with slight billow, taut corners and a thin closed edge. Keep the silhouette sharp and ribs readable from behind. Inspect the connection from above. Add one small hollow angular pink spiral per upper panel and a fine diagonal streak on the lower membrane. Do not transfer Neon Bat's extra rectangular patch.

5. Continue the short overlapping dorsal wedges between the wing roots toward the pelvis. Sweep one continuous tapered tail from the sacrum, outward, up and back into a blunt pointed hook. Use a curve with variable radius. Place five bright pink bands around the local circumference using arc-length UVs. Leave the tip purple. Check for collisions with wings and haunches.

6. Preserve editable symmetry, clean deformation loops and local pivots around jaw, shoulders, wing roots, wrists, hips and tail. Keep flexible surfaces distinct from rigid plates. Use support loops or bevel weights selectively. Preserve strong silhouette breaks while smoothing broad forms. If an existing species contract applies, check shared/Models.luau before naming parts or setting pivots.

## Color, texture and light

Aim for roughly 60% dark aubergine mass, 30% violet secondary planes and wing surfaces, 10% high-intensity accents. Preserve the reference distribution. Start with approximate sRGB colors below, convert to scene-linear when assigning shader sockets, then tune under the final lights.

- Satin body: #211431 shadows, #392052 base, #604080 raised planes, #9270AC cheeks. Nonmetallic Principled surface, roughness 0.38–0.55. Paint broad violet hue shifts and restrained convex highlights. Use cavity masks beneath cheek plates and overlapping ridges. Preserve purple in shadows. Keep studio lighting out of base color.
- Wings: paint per-panel UV gradients from #651776 near spars through #B524C2 to #FA53EF near scallops. Keep the ribs dark with a lavender bevel highlight. Use separate masks for glyphs and bright folds. The membrane must show curvature under neutral light.
- Markings: wrap a luminous bent chevron over each shoulder, a pink elbow band linked to a forked diagonal forearm stripe, a broken diamond on each outer thigh and a small angular hind-shin slash. Follow the hero's orientation and taper. Use UV masks or shallow fitted inlays. Anchor them to the mesh. Keep the center of each thigh symbol dark.
- Separate emission masks for eyes, brows, runes and wing details. Start around 0.4–1 for markings and 1–3 for eyes, then judge by render. Preserve a saturated magenta rim around the palest highlights. Sabers stay mostly reflective. Keep the silhouette readable with bloom disabled.

Use a broad softbox above and camera-left, softer frontal fill around one third of key contribution and a narrow violet rear light to separate dark edges. Add soft blue-gray contact shadows under the paws on a white studio floor. Avoid floating feet, black outlines and depth blur. Compare AgX and Standard on the face and wing crop. Choose the transform preserving pink detail and white fang edges. Apply subtle selective Fog Glow only if needed. Keep the eye, brow and tooth edges distinct at icon size.

## Verification and delivery

Inspect real renders after blockout, sculpt, shading and final lighting. Compare each against the sheet, correct visible errors in the mesh or material, and rerender. Review a 96 px hero beside both parent icons. Check the six views for mirrored glyphs, clipping, stray geometry, tail continuity, paw contact, wing thickness and fang clearance. Inspect clay, wireframe and unlit color passes. Report unresolved differences honestly.

Save a packed editable Eclipse_Master.blend in a new versioned folder, separate from renders. Deliver a transparent hero PNG at least 2048 px wide, a white six-view sheet in the supplied order, and a side-by-side reference comparison. Reopen the saved file in a separate Blender process and verify a render. Report paths and completed checks. If exporting a game mesh separately, bake unsupported shader effects and reimport to check scale, materials, triangle count and names. Do not claim in-game or animation verification from a still render.
