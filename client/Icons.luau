-- The miniatures face +Z, with a fixed three-quarter camera and no render loop.
local v = Vector3.new
local ink, white, gold, amber = "1B1635", "FFFCEE", "FFCA17", "ED7512"
local red, blue, mint = "F63953", "2462EA", "39FBD8"
local function icon(parent, key)
	local vp = Instance.new("ViewportFrame")
	vp.BackgroundTransparency = 1
	vp.Size = UDim2.fromOffset(72, 55)
	vp.Position = UDim2.fromOffset(0, -6)
	vp.Ambient = Color3.fromRGB(184, 185, 217)
	vp.LightColor = Color3.fromRGB(255, 248, 225)
	vp.LightDirection = v(0.5, -1, -0.55)
	local camera = Instance.new("Camera")
	camera.FieldOfView = 23
	camera.Parent = vp
	vp.CurrentCamera = camera
	local function part(c, x, y, z, w, h, d, angle, shape)
		local p = Instance.new("Part")
		p.Anchored = true
		p.Color = Color3.fromHex(c)
		p.Material = Enum.Material.SmoothPlastic
		p.Size = v(w, h, d)
		p.Shape = shape or Enum.PartType.Block
		p.CFrame = CFrame.new(x, y, z) * CFrame.Angles(0, 0, math.rad(angle or 0))
		p.Parent = vp
		return p
	end
	local function dot(c, x, y, z, size)
		return part(c, x, y, z, size, size, size, 0, Enum.PartType.Ball)
	end
	local function disc(c, z, size)
		local p = part(c, 0, 0, z, 0.55, size, size, 0, Enum.PartType.Cylinder)
		p.CFrame *= CFrame.Angles(0, math.pi / 2, 0)
	end
	local roll = -9
	if key == "Cash" then
		for i = -1, 1 do
			local y = i * 0.74
			part("075632", 0, y, 0, 3.92, 0.68, 2.5)
			part("40DD56", 0, y + 0.09, 0, 3.93, 0.39, 2.51)
			part("78FA48", 0, y + 0.31, 0, 3.62, 0.1, 2.22)
			part(amber, 0, y, 0, 1.02, 0.74, 2.6)
			part(gold, 0, y + 0.14, 0, 0.94, 0.51, 2.62)
		end
	elseif key == "Inventory" then
		local leather = "703023"
		part(leather, 0, 1.93, 0, 1.6, 0.35, 0.42)
		for _, side in { -1, 1 } do
			part(leather, side * 0.62, 1.57, 0, 0.35, 0.75, 0.42)
			part(leather, side * 1.72, -0.77, 0, 0.54, 1.57, 1.4)
		end
		part(amber, 0, -0.24, 0, 3.18, 3.35, 1.74)
		part("AF4220", 0, -1, 1, 2.56, 1.35, 0.65)
		part(gold, 0, 0.8, 0.94, 3.31, 1.19, 0.54)
		part(leather, 0, 0.34, 1.31, 0.68, 1.38, 0.22)
		part(gold, 0, -0.06, 1.51, 0.85, 0.69, 0.24)
		part(ink, 0, -0.06, 1.66, 0.39, 0.27, 0.1)
	elseif key == "Shop" then
		part("A03F24", 0, -0.52, 0, 3.5, 2.5, 1.8)
		part(ink, 0, -0.15, 0.92, 3.1, 1.5, 0.18)
		part(gold, 0, -0.86, 1.15, 3.85, 0.34, 0.8)
		for i = -2, 2 do
			local color = i % 2 == 0 and red or white
			local roof = part(color, i * 0.86, 1.18, 0, 0.87, 0.42, 2.95)
			roof.CFrame *= CFrame.Angles(0.34, 0, 0)
			part(color, i * 0.86, 0.56, 1.36, 0.87, 0.56, 0.42)
			part(gold, i * 0.6, -1.45, 0.93, 0.38, 0.48, 0.12)
		end
	elseif key == "Index" then
		part(ink, 0, 0, -0.36, 3.25, 3.9, 0.28)
		part(white, 0, 0, 0, 3, 3.63, 0.6)
		part(blue, 0, 0, 0.45, 3.25, 3.9, 0.34)
		part("1738A4", -1.44, 0, 0.15, 0.53, 3.98, 1.14)
		for s = -1, 1, 2 do
			part(gold, -1.44, s * 1.27, 0.17, 0.6, 0.34, 1.18)
			dot(gold, 0.22 + s * 0.72, 0.48, 0.64, 0.62)
			part(gold, 1.32, s * 1.65, 0.66, 0.6, 0.58, 0.14)
		end
		dot(gold, 0.22, 0.84, 0.64, 0.69)
		part(gold, 0.22, -0.42, 0.65, 1.58, 1.23, 0.65, 0, Enum.PartType.Ball)
		part(red, 0.81, -1.95, 0, 0.54, 0.78, 0.2)
	elseif key == "Slow" then
		roll = 14
		part(ink, 0, -1, 0, 4.65, 0.68, 2)
		part(white, 0, -0.73, 0, 4.62, 0.47, 2.09)
		part(red, 0.73, 0.24, 0, 2.8, 1.62, 1.96)
		part(red, -1.15, -0.04, 0, 2, 1.05, 1.87)
		part(white, 1.13, 1.2, 0, 2.22, 0.41, 2)
		part(ink, 1.13, 1.42, 0, 1.76, 0.12, 1.48)
		for i = 0, 2 do
			part(white, -1.18 + i * 0.42, 0.51 + i * 0.18, 0, 0.19, 0.31, 1.97)
		end
		part(gold, 0.61, 0.13, 1.02, 1.43, 0.35, 0.15, 26)
		part(gold, 1.28, 0.25, 1.02, 0.96, 0.35, 0.15, -30)
	elseif key == "DNA" then
		roll = -41
		part(ink, 0, -2, 0, 0.22, 1.7, 0.22)
		part(white, 0, -1.39, 0, 0.66, 0.59, 0.66)
		part("204F90", 0, 0, 0, 1.64, 2.59, 1.57)
		part(mint, 0, -0.14, 0.06, 1.69, 1.92, 1.65)
		part(white, -0.53, -0.07, 0.91, 0.17, 1.73, 0.1)
		for i = 0, 2 do
			part(ink, 0.49, -0.76 + i * 0.52, 0.92, 0.62, 0.15, 0.1)
		end
		part(white, 0, 1.12, 0, 2.34, 0.37, 1.65)
		part(ink, 0, 1.67, 0, 0.67, 0.83, 0.74)
		part(red, 0, 2.14, 0, 1.75, 0.44, 1.24)
	elseif key == "Creatures" then
		part("1AB982", 0, -0.25, 0, 3.7, 2.9, 2.82)
		part("62EC53", 0, 0.11, 0.24, 3.76, 2.3, 2.62)
		for s = -1, 1, 2 do
			part(gold, s * 1.37, 1.54, 0.12, 0.67, 1.33, 0.8, -s * 24)
			part(white, s * 1.65, 2.04, 0.12, 0.38, 0.52, 0.49, -s * 29)
			part(ink, s * 0.86, 0.3, 1.58, 0.75, 0.96, 0.16)
			dot(white, s * 0.86 - 0.09, 0.51, 1.7, 0.32)
			part(white, s * 0.59, -1.22, 1.56, 0.4, 0.56, 0.42)
		end
		part("B1FF69", 0, -0.71, 1.66, 2.5, 0.93, 0.81)
		for s = -1, 1, 2 do
			part(ink, s * 0.45, -0.65, 2.08, 0.25, 0.35, 0.14)
		end
	elseif key == "Daily" then
		part("CF103E", 0, -0.56, 0, 3.26, 2.62, 2.98)
		part(red, 0, 0.79, 0, 3.68, 0.77, 3.41)
		part(gold, 0, -0.38, 0, 0.74, 3.19, 3.49)
		part(gold, 0, -0.38, 0, 3.75, 3.18, 0.69)
		for s = -1, 1, 2 do
			part(gold, s * 0.76, 1.62, 0, 1.61, 0.81, 0.7, s * 29)
			part(amber, s * 0.84, 1.68, 0.37, 0.83, 0.32, 0.09, s * 29)
		end
		dot(gold, 0, 1.52, 0.12, 1.01)
	elseif key == "Events" then
		part(ink, 0, -1.75, 0, 2.7, 0.6, 1.86)
		part(gold, 0, -1.75, 0.96, 1.5, 0.37, 0.08)
		part(amber, 0, -1.02, 0, 0.7, 1.02, 0.72)
		for s = -1, 1, 2 do
			part(gold, 1.76 * s, 0.89, 0, 1.12, 0.37, 0.53)
			part(gold, 2.1 * s, 0.41, 0, 0.36, 1.14, 0.54)
			part(gold, 1.52 * s, -0.21, 0, 1.41, 0.39, 0.54, s * 27)
		end
		part(amber, 0, -0.18, 0, 2, 0.89, 1.63)
		part(gold, 0, 0.66, 0, 2.75, 1.74, 1.99)
		part("FFEE68", 0, 1.48, 0, 3.16, 0.46, 2.39)
		part(red, 0, 0.55, 1.06, 0.81, 0.81, 0.23, 45)
	elseif key == "Settings" then
		for i = 0, 3 do
			part("DAECFF", 0, 0, 0, 4.36, 0.87, 0.91, 45 * i)
		end
		disc("81A3D6", 0.25, 3.57)
		disc(white, 0.51, 3.21)
		disc(ink, 0.59, 2)
		disc(blue, 0.66, 1.3)
	else
		error("Missing HUD miniature " .. key)
	end
	camera.CFrame = CFrame.lookAt(v(3.9, 3.35, 12.6), Vector3.zero) * CFrame.Angles(0, 0, math.rad(roll))
	vp.Parent = parent
	return vp
end
return icon
