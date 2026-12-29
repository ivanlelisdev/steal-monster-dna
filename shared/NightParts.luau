-- Lightweight server rigs while the packed meshes load, or when EditableMesh
-- memory is unavailable. The first part of each group sits on its Blender pivot.
local bat, cat = {}, {}
local fur, violet, pink = "392052", "784893", "ff40cf"
local function ball(parts, group, color, x, y, z, w, h, d, roll, pitch)
	table.insert(parts, {group, color, x, y, z, w, h, d, roll or 0, pitch or 0, "Ball"})
end

ball(bat, "Body", fur, 0, 1.07, 0.10, 0.67, 0.84, 0.63)
ball(bat, "Body", pink, 0, 0.96, -0.13, 0.46, 0.34, 0.15)
ball(bat, "Head", fur, 0, 1.322, -0.165, 0.43, 0.38, 0.44)
ball(bat, "Head", fur, 0, 1.56, -0.38, 0.90, 0.77, 0.82)
ball(bat, "Head", "201a39", 0, 1.44, -0.79, 0.14, 0.08, 0.09)
ball(bat, "Tail", fur, 0, 0.884, 0.314, 0.22, 0.24, 0.22)
ball(bat, "Tail", fur, 0, 0.6, 0.55, 0.31, 0.78, 0.25, 0, -42)

ball(cat, "Body", fur, 0, 1.42, 0, 1.56, 1.28, 2.78)
ball(cat, "Head", fur, 0, 1.75, -1.38, 1.23, 1.16, 1.26)
ball(cat, "Head", fur, 0, 1.74, -2.02, 1.36, 1.18, 1.56)
ball(cat, "Head", violet, 0, 1.51, -2.56, 1.08, 0.39, 0.70)
ball(cat, "Head", "201a39", 0, 1.55, -2.89, 0.35, 0.2, 0.17)
ball(cat, "Tail", fur, 0, 1.447, 0.92, 0.48, 0.48, 0.52)
ball(cat, "Tail", fur, 0.12, 1.38, 1.76, 0.48, 0.46, 2.13)
ball(cat, "Tail", fur, 0.27, 1.79, 2.45, 0.45, 1.17, 0.45)
ball(cat, "Tail", pink, 0.27, 1.77, 2.45, 0.46, 0.18, 0.46)
ball(cat, "Tail", fur, 0.27, 2.21, 2.04, 0.40, 0.37, 1.23)
for sign, side in {[-1] = "Left", [1] = "Right"} do
	local wing = "Wing" .. side
	ball(bat, "Head", fur, sign * 0.36, 2.04, -0.29, 0.42, 0.99, 0.32, -sign * 21)
	ball(bat, "Head", pink, sign * 0.36, 2.06, -0.42, 0.26, 0.70, 0.11, -sign * 21)
	ball(bat, "Head", pink, sign * 0.21, 1.62, -0.73, 0.20, 0.23, 0.11)
	ball(bat, "Head", "fffcf1", sign * 0.11, 1.33, -0.74, 0.085, 0.17, 0.085)
	ball(bat, wing, fur, sign * 0.24, 1.371, -0.025, 0.18, 0.19, 0.20)
	ball(bat, wing, pink, sign * 1.09, 1.68, 0.08, 1.91, 1.14, 0.13, sign * 38)
	ball(bat, wing, fur, sign * 0.99, 1.85, 0, 1.9, 0.15, 0.15, sign * 33)
	ball(bat, wing, violet, sign * 1.24, 2.32, 0.03, 1.37, 0.23, 0.16)

	ball(cat, "Head", violet, sign * 0.55, 2.12, -1.71, 0.34, 0.69, 0.29, -sign * 29)
	ball(cat, "Head", pink, sign * 0.31, 1.84, -2.65, 0.45, 0.13, 0.16, sign * 33)
	ball(cat, "Head", "fffcf1", sign * 0.29, 0.95, -2.72, 0.21, 1.15, 0.20)
	ball(cat, wing, fur, sign * 0.516, 1.896, -0.561, 0.35, 0.36, 0.33)
	ball(cat, wing, fur, sign * 0.53, 2.55, -0.54, 0.32, 1.66, 0.29)
	ball(cat, wing, pink, sign * 1.14, 3.00, -0.48, 1.93, 1.03, 0.17, sign * 36)
	ball(cat, wing, violet, sign * 1.17, 3.45, -0.53, 1.65, 0.33, 0.26, sign * 19)
	ball(cat, side, fur, sign * 0.796, 1.693, -0.628, 1.0, 1.24, 1.07)
	ball(cat, side, fur, sign * 1.12, 0.9, -1.19, 0.66, 1.87, 0.74, -sign * 16, 32)
	ball(cat, side, pink, sign * 1.12, 0.92, -1.16, 0.69, 0.17, 0.91, 0, 32)
	ball(cat, side, violet, sign * 1.22, 0.24, -1.60, 0.94, 0.48, 1.04)
	local rear = "Rear" .. side
	ball(cat, rear, fur, sign * 0.74, 1.492, 0.864, 0.96, 1.33, 1.15)
	ball(cat, rear, fur, sign * 0.86, 0.81, 1.45, 0.58, 1.53, 0.59, 0, -34)
	ball(cat, rear, violet, sign * 0.90, 0.24, 1.69, 0.81, 0.48, 1.04)
end
return { [28] = bat, [44] = cat }
