# Moss Kong | Blender modeling, shading and reference matching

Build the standard Moss Kong collector as one editable 3D character in Blender. Execute the modeling, look development, rendering and visual corrections with the available Blender tools. Follow project AGENTS.md and applicable Blender skills. Check the installed version before using Blender APIs. Work in a separate versioned file and preserve the live scene, other assets and game generators.

## Design authority

Use the attached MOSS KONG sheet (1536 × 1024) and compare the hero to assets/concepts/Collectors.png, first row, second creature. Inspect Guardians.png to distinguish this species from Giant Gorilla and Venom Kong. Keep the compact fighter silhouette of the collector. No giant boss armor, vines, tail, horns, weapons, visible fur strands or extra studs.

The recognizable shapes are a low roaring head between humped shoulders, two massive curled fists planted far apart, thick lime wrist cuffs and a layered leaf mantle sitting across the upper back. Preserve the warm chocolate planes and clean beveled edges. The body should look ready to surge forward under its own weight.

Use FRONT ¾ facing screen right for the final hero. Use FRONT for expression, fist spacing and symmetry, SIDE for depth and elbow flexion, TOP for overlap, BACK for visible leaf tips and REAR ¾ for how the mantle sits over the shoulders. Treat the drawings as illustrated projections. Lock a single model and pose. Resolve conflicts by matching the hero and front first, then check the other angles. Rotate cameras only.

## Measured guides

Place cropped panels as non-rendering image empties. Exclude titles, labels and shadows. Coordinates below refer to the complete sheet from its upper left corner, x rightward and y downward. Rescale if the source resolution differs. Treat landmarks as approximate projected targets.

- FRONT spans x 539–1017, y 83–451. Use center x 779. Overall width is about 1.30 times height. The crown ridge narrowly clears the leaf tips. Avoid an upright neck.
- Ears centered near (699,184) and (861,184). Eyes near (750,183) and (810,183). The brow dips at x 780. The nostrils sit near y 198, mouth opens around y 215 and chin ends near y 289. Cheek planes are roughly 145 px across. A single cuff is slightly wider than the face.
- Viewer-left green cuff occupies approximately x 539–700, y 264–385 including its tilt. Its lower edge arches up toward the middle of the fist near y 339. The fist fills roughly x 555–698 down to y 451. Mirror for the other arm. Rear feet appear between the fists at y 433 because they are farther from the camera. Keep all four contact patches on the same physical plane.
- SIDE spans x 1081–1478, y 78–452. Rear heel near x 1088, hip near (1160,318), bent knee near (1200,358), elbow near (1260,266), cuff center near (1325,333), knuckle contact near (1345,449). Nose projects right to x 1478 beyond the forward knuckles. Keep white space beneath the chest between arms and hind legs.
- BACK center x 776. The lowest central leaf ends near y 705, well above the rump. TOP center x 1263, with the head pointing down the page. The mantle stays within the shoulder mass. Leave the head, ears and outer arm contours visible.

## Construction sequence

1. Establish the weight and silhouette. Block a wide sloping rib cage, small tucked pelvis, short bent hind legs and barrel shoulders. Push the shoulder girdle up behind the skull. Shape massive upper arms, taper into the wrist and build broad fists. Use a shared floor at Z=0. Check a low side camera for floating knuckles and a front camera for clear negative space. Render black silhouettes before adding surface details.

2. Sculpt the face around the expression. Use a broad angular skull that narrows into the chin, a centered raised brown keystone crest with stepped side planes, and small rounded cupped ears with taupe rims and deep centers. Build a thick continuous warm-beige V brow with a central crease, sharply descending toward the nose. Recess the amber eyes beneath it. Keep near-black pupils, thin warm-white sclera accents and crisp upper catchlights. Check that anger survives at thumbnail scale.

3. Project the muzzle forward in profile. Form a single thick light taupe rim around the open mouth with a broad nose bridge, two dark slanted nostrils and a squared rounded chin. Sculpt the recessed oral cavity in dark burgundy, a raised coral tongue, tiny upper center incisors, two downward ivory upper canines and two smaller upward lower teeth. Preserve visible dark space above the tongue. Teeth stay inside the muzzle silhouette. Separate the lower jaw with a hinge near the ear for later posing. Check the side view for tooth and lip intersections.

4. Shape the broad chest into two muted cocoa pectoral planes meeting at a center seam, with a narrower curved belly band below. Use large deliberate planes for the deltoids, elbow wedges, haunches and calves. Keep the rump compact and the feet short, wide and flat with subtle toe grooves. Avoid visible ball joints.

5. Make the fists a focal point. Construct the three broad visible finger columns on each hand with squared cross-sections, distinct bends, narrow dark grooves and softened facets. Curl the ends underneath to bear weight. Wrap the shorter thumb against the inner side, facing the other hand. Mirror the anatomy. Flatten the actual knuckle contact surfaces slightly and check them from below. Keep the grip closed.

6. Model each cuff as a fitted thick polygonal sleeve around the tilted forearm, with an inner wall, substantial beveled rims and a darker underside. Align its axis with the wrist. Use the front and hero to position broad irregular segments and a few raised chamfered lime square tiles. Two large tiles dominate the front arc and a smaller one is visible around the outer return. Stagger their heights as shown. Check the side for clearance from the elbow and curled thumb. Do not distribute identical bolts around a cylinder.

7. Build the leaf mantle as individually editable, thick pointed leaves. Give each a central ridge, two broad sloped faces, a slightly convex underside and a gently bent tip. Nest the bases against the upper back. From TOP place two dominant diamond-marked leaves along the spine, then fan shorter paired leaves outward in overlapping tiers. From BACK the upper central cap overlaps a longer downward leaf. From FRONT small outer leaves hang beside the ears. Keep light lime top faces, rich green sides and olive undersides. Add small raised diamond or square pads only on selected leaves shown in the sheet. Resolve the differing leaf counts with one physically plausible layered arrangement. Avoid flat cards, floating tips at the roots and a bushy spherical mass.

Keep flexible anatomy clean around joints. Use controlled bevel widths, support loops and smooth normals on selected surfaces. Preserve broad planar changes under the light. Check the face, outline and stance before adding raised pads. Keep cuffs, leaves, eyes, jaw and teeth separately named and editable. Respect existing project pivots and species IDs if present.

## Surface and light

Use the following sampled display colors as rendered comparison targets. They already contain illumination. Tune base colors under the studio lights. Convert sRGB to linear for direct shader socket assignment.

- Use warm dark umber shadows, chest midtone #796358 and a lit crest plane near #BD8884. Keep the body dielectric with broad satin highlights, starting roughness 0.48–0.62. Paint subtle warm plane variation. Avoid stone cracks and noisy fur textures.
- Aim for the lit brow near #DFC6BB and muzzle near #E9D7CE, with tongue near #F26F64. Use softer roughness on lips and tongue, glossy eyes with a small softbox reflection, and warm ivory teeth.
- Cuff faces near #ABDA32, tile highlights #E2F77F, leaf midtones #ACD937 and bright tips #CCEE49. Keep lime vivid through pigment and lighting. Use zero emission. Make the cuffs slightly smoother than the leaves. Paint restrained root-to-tip gradients and use subtle cavity shading beneath overlaps, between fingers and inside ear bowls. Keep the albedo free of fixed studio shadows.

Light with a large softbox above camera-left, a broad frontal fill starting at one third of key contribution and a gentle high rear light catching crest, leaves and shoulder edges. Use a white studio sweep with soft blue-gray shadows, darkest directly beneath the fists and feet. Keep the ear cavities readable. No bloom, outlines, depth blur or clipped lime highlights. Compare AgX and Standard on identical face and leaf crops. Choose the closest match. Start with orthographic technical cameras and a long-lens hero slightly above eye level. Match camera elevation before adjusting anatomy.

## Verify and deliver

Inspect actual rendered images after blockout, sculpt, materials and lighting. Overlay front and side renders at 50% opacity using uniform scale. Compare the hero with the collector at full size and 96 px. Correct the largest visible mismatch and rerender. Check the V brow, tooth spacing, knuckle contact, cuff tilt, leaf layering and rear stance. Inspect clay, wireframe and unlit color passes. Verify normals and accidental intersections. Report any unresolved difference without inventing an accuracy score.

Save a packed editable MossKong_Master.blend in a new versioned folder. Keep separate renders for a transparent hero at least 2048 px wide, a white six-view sheet in the supplied order, and a side-by-side reference comparison. Reopen the saved scene in a separate Blender process and verify a render. Return the paths and checks actually performed. This task covers Blender art only. Leave game integration and animation testing for their own tasks.
