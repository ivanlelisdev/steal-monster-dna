# Clovercap | Blender character modeling and look development

Build an editable 3D Clovercap in Blender using the available Blender tools. Execute the work through actual test renders, visual corrections and delivery. Follow project AGENTS.md and relevant Blender skills. Check the installed Blender version. Work in a new versioned file. Preserve live scenes, game generators and playable assets.

## Visual target

Use the attached CLOVERCAP sheet or assets/concepts/Clovercap-Turnaround.png. Compare against assets/concepts/Collectors.png, first row, third character. Check Guardians.png for the distinction in detail level. Preserve the playful Grasslands collector. Its identity comes from the upward gaze, joyful open smile, large cream throat, planted squat and one oversized clover held like a parasol.

Match FRONT ¾ facing screen right for the hero and the original icon for the gesture. FRONT sets facial proportions and grip. SIDE sets the projecting lip and haunch depth. BACK and REAR ¾ establish the uninterrupted green back and underside of the leaves. TOP shows leaflet overlap and canopy offset. The illustrated views vary in leaf arrangement and camera elevation. Use one physically consistent model, with one grip and one canopy. Move the cameras around a locked pose. Favor the original icon and FRONT ¾ where views conflict.

## Calibrate before modeling

Load the six cropped panels as non-rendering reference guides. Ignore titles and shadows. Use orthographic cameras for comparison. Coordinates below refer to the complete 1536 × 1024 sheet, measured from the top left. Rescale for other resolutions. Use these approximate projected targets, allowing for camera elevation.

- FRONT full silhouette x 591–970, y 85–449. The frog alone spans about 308 px across and 228 px high. Center the face at x 743, not the center of the full silhouette. The asymmetry is essential.
- Eye centers near (674,261) and (807,261). Each visible dark eye is about 56 × 59 px. The centers are about 2.35 eye widths apart. Keep the bridge low between the raised eye housings.
- Nostrils near (730,268) and (759,268). Lip corners near (640,323) and (842,323). The dark mouth opens from approximately x 700–788 with its top near y 290 and rounded bottom near y 334. The cream belly ends near y 429.
- The planted forefoot centers near (675,434). The opposite hand grips the stem near (831,383). Stem base near (799,441). Canopy hub near (836,149), roughly 93 px to the viewer's right of face center. Canopy width about 338 px, roughly 1.10 times the width across the frog's feet.
- In SIDE the rump extends to x 1100, snout reaches x 1351 and the toes rest near y 449. Keep the full belly and the rounded wedge of folded hind leg. In the hero leave a small sliver of negative space above the eyes.

## Shape and pose

1. Block the whole frog and parasol together. Establish one floor plane. Build a squat pear-shaped body with a broad head flowing directly into the back. No neck seam. Place the belly low between the thighs. Use cross-sections and controlled sculpting to form a soft dome over the spine. Match the icon's restrained facets and rounded bevels. Avoid obvious stacked spheres.

2. Model the face as a wide shallow wedge. Sweep a thick lime upper lip in a continuous arch from cheek to cheek, highest at the center in front view. Let it project forward in profile and wrap back toward the eye bases at both ends. Inset two tiny dark oval nostrils. Recess a broad toothless smiling cavity with a dark red upper palate and a rounded coral tongue rising from below. Keep a narrow ivory rim below the mouth leading into a single convex cream throat and belly. Follow the lip curve with edge loops. Inspect from below for holes.

3. Blend two widely spaced eye mounds into the skull. Seat glossy dark domes inside thin lime rims. Give each eye a large near-black pupil area, muted plum lower crescent and a broad white upper-left reflection. Use a shared softbox reflection or controlled catchlights. Aim both eyes gently upward together. Keep the far eye naturally foreshortened in the hero. No white sclera, lashes, brows or emissive eyes.

4. Fold both large rear thighs against the flanks. Model the compressed lower legs and short wide toes with pale butter-colored tips. Show three distinct rounded toe pads on each visible planted foot. The frog's anatomical RIGHT foreleg rests in front on the viewer's left. The anatomical LEFT forefoot curls around the stem on the viewer's right. Break mirror symmetry at the shoulders. Model the stacked rounded digits wrapping visibly across the stem and a supporting digit behind it. Check the contact from both sides. The rear camera must show the grip on the viewer's left. Keep the same grip overhead even where the TOP illustration hides it.

5. After the silhouette matches, fit a small raised pale lime beveled square to the free forearm and the visible raised tiles on the upper hind thighs. Align with the limb curvature. Keep the back plain green. No extra ornaments, mushroom cap, clothing or realistic frog warts.

## Clover construction

Trace one slender curved green stem from its floor contact through the curled hand up to the underside of the offset hub. Use a beveled Bézier curve with a gently varying radius. In FRONT aim for a shaft roughly 18–22 px thick. Let the shaft bow outward above the grip and bend back toward the hub. Keep the stem clear of the cheek. Inspect a close-up of the grip with the hand temporarily hidden and again with it visible.

Construct four primary heart-shaped leaflets around one junction, following the original collector icon. Some overlapping lobes in the generated sheet read as extra leaves. Preserve the four-leaf identity. Build each leaflet from a tapered root to a broad paired-lobe tip with a shallow notch. Use a recessed center crease, two gently domed halves, thick softened edges and a darker closed underside. Slightly vary pitch, length and roll. Match the hero's long lower-right sweep, raised top-left leaflet and foreshortened front lobe. Show some underside at the far edge. Avoid a flat symmetrical disk. Check the exposed hub from TOP and stem attachment from BACK. Organize the stem and leaflets under one editable prop parent with pivot at the grip.

## Texture and light

Use sampled display colors as visual targets under lighting. Convert sRGB correctly for Blender's linear node inputs. Do not bake highlights into the base color.

- Skin: apple green midtones around #A8C827, bright lip near #E3F665, richer olive folds. Use broad satin dielectric highlights, roughness 0.38–0.50. Paint subtle gradients around the eye rims, cheeks and haunches. Avoid wet slime.
- Throat: warm vanilla around #E9D3AA. Toe caps near #FAEEB3. Keep the throat softly shaded and slightly warmer toward the floor.
- Mouth: deep wine #390605 with a coral tongue near #FD7760. Lower iris crescent near #694043. Use glossy eye roughness around 0.10–0.18 and preserve the dark pupil beneath the reflection.
- Clover: lime tops, yellow-green bevels, olive undersides and dark green stem near #4A620A in shadow. Use local UV gradients from the base outward. Shade the crease through geometry. Keep all materials nonmetallic and non-emissive. Restrict cavity shading to actual overlaps.

Place a broad key above camera-left, a gentle front fill below canopy height and a subtle rear strip for the leaf edges. Keep a natural canopy shadow without losing the eyes. Use a clean white studio background and soft blue-gray contact shadows under toes, belly and stem base. Check AgX and Standard on the same crop for lime saturation, cream separation and eye highlights. Disable bloom and depth blur.

## Validation and delivery

Render flat silhouettes first, then clay, then final materials. Compare front and hero overlays at 50% opacity using uniform scale. Inspect face, grip, stem clearance and leaf thickness in close-up. Compare a 96 px hero thumbnail side by side with the original collector icon. Correct the largest visible differences and rerender. Check all six views, especially the grip reversal from behind, toe contact and whether the canopy obscures the gaze. Inspect normals, seams and unintended intersections.

Save a packed editable Clovercap_Master.blend with named body, eyes, mouth, limbs, clover, cameras, lighting and reference collections. Keep renders separate. Deliver a transparent hero PNG at least 2048 px wide, a white six-view sheet in the supplied order and a side-by-side reference comparison. Reopen the saved file in a separate Blender process and verify a render. Report file paths, checks performed and remaining differences. Scope is Blender art only. Do not claim game or animation validation.
