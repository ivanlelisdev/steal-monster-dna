# Neon Bat | Blender modeling and look development

Build one editable 3D Neon Bat in Blender using the available Blender tools. Execute the work through final renders and visual corrections. Use the attached six-view NEON BAT sheet (assets/concepts/NeonBat-Turnaround.png) and the original Neon Bat in assets/concepts/Collectors.png, bottom row, fourth column. Follow the project AGENTS.md. Check Blender version and work in a separate new file. Preserve live scenes, existing assets and generators. This is a Blender art task only.

## Match the character before detailing

Use FRONT for bilateral proportions and wing landmarks, FRONT ¾ for character appeal and the original collector icon for the expression and flying gesture. Use SIDE for muzzle projection and body pitch, BACK for the rear surfaces and TOP for wing sweep. The sheet is illustrated. Its side wing is opened toward the camera and the top ears are stylized. Resolve these with one coherent volume. Keep the same pose and mesh for every camera. Record any compromises.

Load the views as non-rendering reference images. Crop out labels and shadows. Use orthographic cameras for comparisons. Align the centerline and scale uniformly. In the supplied 1536 x 1024 sheet the FRONT silhouette spans approximately x=525–1040, y=157–422. Use these approximate pixel landmarks, origin at upper left, as initial projected targets. Recheck against the actual file.

- Centerline x=784. Wingspan about 1.95 times ear-tip-to-tail height. Head excluding ears about 105–110 px wide, roughly one fifth of the span. Waist narrower than head.
- Ear tips near (712,157) and (849,158). Crown near (784,224), nose (786,281), chin (785,318), tail tip (774,422). Preserve the considerable ear height above the crown.
- Trace the viewer-left wing from outer tip (525,191) through its arched leading edge near (604,160), raised wrist near (678,190), inner fork near (695,260) and shoulder behind the cheek. The two projecting lower rib tips land near (559,304) and (656,350). Mirror across the centerline as a starting point. Follow the image contours between landmarks with curved edges.
- For the hero camera face screen-right, both eyes visible, near wing broad, far wing foreshortened, tiny hind feet and pointed tail trailing lower left. Keep a clear white gap between ear and wing. Hover above a soft detached shadow.

Render a flat black silhouette and neutral clay front and hero pair first. Overlay on the references at 50% opacity. Correct skull width, ear lean, wing arcs, scallop depth and tail placement before shading. Check at 96 px wide. The ears, grin and wing tips must still read.

## Construct the volumes

Sculpt a compact, softly faceted plum head, broad around the cheeks with a low crown and a short projecting muzzle. Shape the cheek-to-mouth planes and brow into the skull. Add a subtle lighter violet kite-shaped forehead plane. Keep the large swept leaf ears thick at the base, cupped through the middle and tapered to sharp tips. Build dark raised rims, recessed hot-pink inner bowls and a lighter angular fold low inside each bowl. The backs are solid violet.

Capture a playful, determined grin. Model large glossy inset eyes with upper lids slanting down toward the nose, near-black pupils, luminous magenta lower iris crescents and crisp white upper catchlights. Preserve dark pupils. Use a tiny rounded triangular dark nose. Recess the smiling mouth into the muzzle, with a dark wine interior, coral tongue and exactly two small ivory upper fangs. Check that the far eye and fang occlude naturally in profile.

Build a small pear-shaped torso tucked under the head, a dark throat bib, curved magenta belly patch, two tiny curled forepaws held forward, two swept-back hind feet and one longer pointed central tail. Keep paws separate from the wing roots. Use restrained planar transitions on the back. Avoid extra claws, fur strands, clothing, studs or armor.

## Wing construction is the highest priority

Build one wing from an editable branching frame and fitted membrane panels. Mirror it. Use tapered custom cross sections with broad highlight planes and narrow rounded bevels. The raised wrist has a little pink-purple thumb spur. The heavy leading spar arches outward, and two tapered ribs fan down to distinct sharp tips. Recreate the three concave trailing spans per side. Preserve the swooping outer outline. Vary thickness from shoulder to tips.

Fit subdivided panel grids to the actual rib edges. Bow each panel gently between ribs with tension toward the tips. Give the skin a thin closed edge and consistent normals. Inspect from behind and edge-on for gaps, clipping, paper-flat surfaces and pinching. Keep the root anchored behind the shoulder and preserve a clean hinge region for later posing.

On EACH wing place one slightly tilted raised pink hollow square with a dark center on the upper outer panel and one smaller filled pink tilted rectangle below the diagonal rib. Follow the surface curvature. Add the fine tapered pink-white streaks running inward from the scallops using UV masks. Keep the membrane continuous. Check markings on both faces against BACK. Avoid extra symbols.

## Texture and shade

Use restrained stylized dielectric shading, broad clean planes and softened bevels. Start with these approximate sRGB swatches and tune by rendered comparison. Convert correctly when scripting linear shader inputs.

- Body and ribs: deep aubergine #251535, plum #49305F, lavender highlights #81569F. Principled metallic 0, roughness 0.4–0.55. Use painted local color gradients and subtle curvature highlights. Deepen only the recesses under the cheeks, inside ears and along wing joints. Avoid baking studio shadows into base color.
- Membranes: paint a UV distance-to-scallop mask per panel. Blend deep mulberry #651955 near the spars through saturated orchid #B62AA9 to hot pink #FA43E6 along the free edge. Keep the brightest band narrow. Use a separate emission mask for edges, streaks and sigils, starting around 0.3–0.8 strength. Keep the shaded membrane visible with emission disabled. Avoid transparent glass and uniform neon outlines.
- Ear interiors and belly: use related raspberry pink gradients with darker roots. Keep the belly less luminous than wing edges. Eyes: glossy cornea, roughness around 0.15, iris-only glow. Teeth warm ivory, tongue satin coral. Ensure masks stay attached when posing.

## Light and render

Use a white studio background and a separate matte shadow receiver below the hovering bat. Set a broad key above camera-left, about one wingspan wide, soft front-right fill around one third of key contribution, and a restrained lavender rear strip to separate dark ear and wing rims. Adjust distance and power to preserve the dark plum body. Keep the shadow diffuse, pale blue-gray and clearly detached. No depth of field.

Use Cycles for the final if available. Compare AgX and Standard on the same crop. Choose the view that preserves saturated pink gradients, dark violet separation and white catchlights without clipping. Review the uncomposited render first. If needed, isolate emission for very subtle Fog Glow. Keep square openings, pointed tips and white gaps crisp. No global haze.

## Verify and deliver

Render FRONT, FRONT ¾, SIDE, REAR ¾, BACK and TOP from the same model. Inspect actual images after blockout, detailing and lighting. Compare front and hero against the reference side by side and overlaid. Fix the largest discrepancies and rerender. Check the original collector icon alongside a 96 px hero thumbnail. Inspect an unlit color pass, clay pass and wireframe for problems hidden by lighting. Check wing seams, face intersections, normals, UV stretching and symmetry. Never substitute image planes for actual geometry.

Save a versioned editable NeonBat_Master.blend with packed textures, separate named collections for geometry, references, cameras and lighting, a transparent hero PNG, white-background six-view PNG in the supplied order, and a reference comparison PNG. Keep source and renders separate. Reopen the saved file in a separate Blender process and verify a render. Report exact paths, visible remaining differences and any checks you could not run. Do not claim Roblox integration or animation readiness without testing.
