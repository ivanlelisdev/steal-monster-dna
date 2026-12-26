local Config = require(game.ReplicatedStorage.Shared.Config)
local v, hex = Vector3.new, Color3.fromHex
local dark, rubber, white = hex("15213E"), hex("273453"), hex("F6FAFF")
local neon, drum, fin = Enum.Material.Neon, Enum.PartType.Cylinder, Enum.PartType.Wedge
local colors = {
	{ "199AF5", "5FF9FF" }, { "5EC02B", "DBFF44" }, { "FF8310", "FFE95C" }, { "803BDB", "FF79F3" },
	{ "D82531", "FF9B16" }, { "3FA6F7", "95FFF9" }, { "6827A4", "ADFF15" }, { "F99B13", "FFF398" },
}

local function screen(panel, face, nextTier)
	local gui = Instance.new("SurfaceGui")
	gui.Face, gui.LightInfluence, gui.Active = face, 0, false
	gui.CanvasSize = Vector2.new(480, 128)
	gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	gui.Parent = panel
	local label = Instance.new("TextLabel")
	label.Size, label.Position = UDim2.fromScale(0.95, 0.82), UDim2.fromScale(0.025, 0.09)
	label.Font, label.TextColor3, label.TextSize = Enum.Font.FredokaOne, white, 53
	label.Text = nextTier and "Upgrade  $" .. Config.num(nextTier.price) or "MAX LEVEL"
	label.BackgroundColor3 = Color3.new(1, 1, 1)
	label.BorderSizePixel = 0
	Instance.new("UICorner", label).CornerRadius = UDim.new(0.2, 0)
	local gradient = Instance.new("UIGradient", label)
	gradient.Rotation = 90
	gradient.Color = if nextTier then ColorSequence.new(hex("A5FF32"), hex("28B625"))
		else ColorSequence.new(hex("FFE882"), hex("FA8F00"))
	local stroke = Instance.new("UIStroke", label)
	stroke.Color, stroke.Thickness = dark, 5
	label.Parent = gui
end

return function(anchor, tier, purchase)
	local machine = Instance.new("Model")
	machine.Name = Config.treadmill[tier].name .. " " .. tier
	machine:SetAttribute("Tier", tier)
	machine:SetAttribute("Anchor", anchor)
	machine:AddTag("TrainingMachine")
	machine:SetAttribute("Start", anchor + v(0, 1.1, -5.1))
	local palette = colors[(tier - 1) % #colors + 1]
	local paint, light = hex(palette[1]), hex(palette[2])
	local trim = if tier == 6 or tier == 8 then white else dark
	local function part(x, y, z, size, color, material, shape, pitch, roll)
		local p = Instance.new("Part")
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery = true, false, false, false
		p.Size, p.Color = size, color
		p.Material, p.Shape = material or Enum.Material.SmoothPlastic, shape or Enum.PartType.Block
		p.CastShadow = material ~= neon
		p.CFrame = CFrame.new(anchor + v(x, y, z)) * CFrame.Angles(math.rad(pitch or 0), 0, math.rad(roll or 0))
		p.Parent = machine
		return p
	end
	local deck = part(0, 0.55, 0, v(8, 1, 11), rubber)
	deck.CanCollide, deck.CanQuery = true, true
	part(0, 0.56, 5.24, v(6.1, 0.95, 0.95), dark, nil, drum)
	for n = 0, 5 do
		local dash = part(0, 1.1, 1.7 * n - 4.25, v(5.8, 0.09, 0.32), light)
		dash:SetAttribute("Step", n)
		dash:AddTag("BeltMark")
	end
	for s = -1, 1, 2 do
		local x = s * 3.6
		part(x, 0.76, 0, v(1.2, 1.36, 11.3), trim)
		part(x, 1.46, 0, v(1.08, 0.19, 11.25), paint)
		part(x, 0.86, 5.68, v(0.86, 0.32, 0.1), light, neon)
		part(x, 3, -4.23, v(0.8, 4.1, 0.8), paint, nil, nil, -14)
		part(x, 3.8, -1.45, v(0.72, 0.72, 6.8), trim)
		part(x, 3.8, 1.43, v(0.78, 0.78, 1.2), paint)
		part(x, 3.83, 2.08, v(0.56, 0.31, 0.13), light, neon)
		if tier >= 2 then
			part(x, 2.55, 1.33, v(0.63, 3.14, 0.59), paint, nil, nil, -34)
			part(x, 4.18, -1.85, v(0.34, 0.1, 4.92), light, neon)
		end
		if tier == 2 then
			for i = 0, 2 do
				part(x, 1.85, 2.45 + i, v(1, 0.82, 0.7), light, nil, fin)
			end
		elseif tier == 3 or tier == 5 then
			for i = 0, tier == 3 and 0 or 1 do
				local y = 1.8 + i * 1.33
				part(s * 4.42, y, -0.35, v(1.62, 1.62, 6.7), trim, nil, drum, 90, 90)
				for j = 0, 2 do
					part(s * 4.42, y, 3 + j * 0.15, v(0.22, 1.86 - j * 0.53, 1.86 - j * 0.53),
						({ paint, dark, light })[j+1], j == 2 and neon or nil, drum, 90, 90)
				end
			end
			if tier == 5 then
				part(s * 4.55, 4.7, -2.85, v(0.7, 3.7, 3.6), paint, nil, fin, 14)
				part(s * 4.96, 4.75, -2.65, v(0.19, 2.6, 2.5), light, neon, fin, 14)
			end
		elseif tier == 4 then
			for i = 0, 2 do
				local z = 2.9 - 2.65 * i
				part(s * 4, 2.65, z, v(0.72, 3.7, 0.72), paint, nil, nil, -21)
				part(s * 4, 4.49, z - 0.7, v(1, 1, 1), light, neon, Enum.PartType.Ball)
			end
		elseif tier == 6 or tier == 8 then
			for i = 0, 3 do
				local h = 5.7 - i * 1.03
				part(s * 4.2, 1.38 + h * 0.46, i * 1.95 - 2.85, v(0.94, h, 1.74),
					i % 2 == 0 and paint or white, nil, fin, tier == 6 and -15 or 15, -s * 17)
			end
		elseif tier == 7 then
			for i = 0, 1 do
				local z = -3 + 4.7 * i
				part(s * 4.68, 3.3, z, v(4.35, 1.65, 1.65), light, neon, drum, 0, 90)
				for _, y in { 1.26, 3.3, 5.34 } do
					part(s * 4.68, y, z, v(0.56, 2, 2), paint, nil, drum, 0, 90)
				end
				part(s * 4.68, 5.76, z, v(0.36, 1.48, 1.48), dark, nil, drum, 0, 90)
			end
		end
	end
	if tier == 8 then
		for i = -2, 2 do
			part(i * 1.18, 7, -4.8, v(1.6, 1.6, 0.7), paint, nil, nil, 0, 45)
		end
		part(0, 7.7, -4.8, v(1.66, 1.66, 0.86), light, neon, nil, 0, 45)
	end
	local panel = part(0, 4.34, -1.54, v(5.2, 1.24, 0.22), dark)
	panel.Name, panel.CanQuery = "Upgrade", true
	local nextTier = Config.treadmill[tier + 1]
	screen(panel, Enum.NormalId.Back, nextTier)
	screen(panel, Enum.NormalId.Front, nextTier)
	if nextTier and purchase then
		local click = Instance.new("ClickDetector", panel)
		click.MaxActivationDistance = 16
		click.MouseClick:Connect(purchase)
	end
	return machine
end
