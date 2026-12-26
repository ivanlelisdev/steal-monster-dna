-- One local vial per extraction. All positions are authored in the vial's upright frame.
local v, at = Vector3.new, CFrame.new
local ink, enamel = Color3.fromHex("171938"), Color3.fromHex("536499")
local pearl, gold = Color3.fromHex("F1FAFF"), Color3.fromHex("FFB83A")
local neon = Enum.Material.Neon
local axis = CFrame.Angles(0, 0, math.pi / 2)

return function(parent)
	local model = Instance.new("Model")
	model.Name = "DNA Capsule"
	local parts, offsets, frames, accents = {}, {}, {}, {}
	local function piece(shape, cf, size, tint, material)
		local part = Instance.new("Part")
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
		part.Shape = shape
		part.Material = material or Enum.Material.SmoothPlastic
		part.Size = size
		part.Color = tint or pearl
		part.Parent = model
		table.insert(parts, part)
		table.insert(offsets, cf)
		if not tint then
			table.insert(accents, part)
		end
		return part
	end

	local function disc(y, diameter, height, tint, material)
		return piece(Enum.PartType.Cylinder, at(0, y, 0) * axis, v(height, diameter, diameter), tint, material)
	end
	local glass = disc(0, 1.17, 1.83, Color3.fromHex("243361"))
	glass.Transparency = 0.59
	for _, side in { -1, 1 } do
		disc(side * 0.87, 1.24, 0.09, nil, neon)
		disc(side * 0.96, 1.43, 0.12, ink)
		disc(side * 1.10, 1.32, 0.17, enamel)
		disc(side * 1.22, 1.38, 0.09, gold)
		disc(side * 1.30, 1.13, 0.09, ink)
		disc(side * 1.36, 0.78, 0.06, nil, neon)
		for i = 1, 6 do
			local band = CFrame.Angles(0, i * math.pi / 3, 0) * at(0, side * 1.10, 0.66)
			piece(Enum.PartType.Block, band, v(0.29, 0.15, 0.07), nil, neon)
		end
	end

	local function link(a, b, width, tint)
		local cf = CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0)
		piece(Enum.PartType.Cylinder, cf, v((a - b).Magnitude + 0.035, width, width), tint, neon)
	end
	local lastA, lastB
	for i = 0, 12 do
		local y = v(0, (i - 6) * 0.14, 0)
		local angle = i * math.pi / 6
		local radius = v(math.cos(angle), 0, math.sin(angle)) * 0.36
		local a, b = y + radius, y - radius
		if lastA then
			link(lastA, a, 0.15)
			link(lastB, b, 0.13, pearl)
		end
		if i % 2 == 1 then
			link(a, b, 0.068, gold)
		end
		lastA, lastB = a, b
	end
	local glow = Instance.new("PointLight")
	glow.Range = 5
	glow.Parent = glass

	local lastSize = 1
	return function(cf, color, progress, time, pulse, size)
		if lastSize ~= size then
			model:ScaleTo(size)
			lastSize = size
		end
		-- A quadratic angle gives continuous acceleration over the four-second charge.
		local turn = time * (3 + progress * 4)
		local tilt = 0.12 + 0.16 * progress
		local spin = cf * CFrame.Angles(tilt * math.sin(turn), 0, tilt * math.cos(turn)) * CFrame.Angles(0, turn, 0)
		for i, offset in offsets do
			local p = offset.Position
			frames[i] = spin * at(p * size) * offset.Rotation
		end
		for _, part in accents do
			part.Color = color
		end
		glow.Color = color
		glow.Brightness = 0.35 + progress + pulse * 2
		if not model.Parent then
			model.Parent = parent
		end
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end
