local tags = game:GetService("CollectionService")
local C = require(game.ReplicatedStorage.Shared.Config)
local K = require(script.Parent.Kit)
local v, at, turn = Vector3.new, CFrame.new, CFrame.Angles
local white, bone = Color3.new(1, 1, 1), Color3.fromHex("FFE4B1")
local neon = Enum.Material.Neon
local stone = { "59423E", "955128", "4469A2", "412947", "41235D" }
local visible = {}

local function build(node)
	local kind, zone = node:GetAttribute("Kind"), node:GetAttribute("Zone")
	local rank = node:GetAttribute("Rarity")
	local rarity = C.rarities[rank]
	local tint = rarity.color:Lerp(white, 0.16)
	local accent, rock = C.zones[zone].color, Color3.fromHex(stone[zone])
	local base = at(node.Position - v(0, 2.5, 0))
	local model = Instance.new("Model")
	model.Name = "LocalSpecimen"
	local orbit = Instance.new("Model")
	orbit.Parent = model
	local function part(cf, size, color, material, parent)
		local p = Instance.new("Part")
		p.Anchored = true
		p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
		p.Color, p.Size, p.CFrame = color, size, base * cf
		p.Material = material or Enum.Material.SmoothPlastic
		p.Parent = parent or model
		return p
	end
	local function oval(cf, size, color, material)
		local p = part(cf, size, color, material)
		p.Shape = Enum.PartType.Ball
		return p
	end
	local function disk(y, d, h, color)
		local p = part(at(0, y, 0) * turn(0, 0, math.pi / 2), v(h, d, d), color)
		p.Shape = Enum.PartType.Cylinder
		return p
	end
	local function radial(i, n)
		return turn(0, i * math.pi * 2 / n, 0)
	end
	disk(0.09, 3.8, 0.18, rock)
	disk(0.21, 3.45, 0.09, tint).Material = neon
	disk(0.29, 3.18, 0.13, rock)
	local height = kind == 1 and 1.87 or 2.45
	local center = at(0, height, 0)
	if kind == 1 then
		-- Ammonite with stepped ivory ridges, set in a fractured geode.
		local face = center * turn(0, 0.38 * math.sin(node.Position.X), 0)
		oval(face, v(2.98, 2.98, 1.26), rock:Lerp(accent, 0.24))
		for i = 0, 16 do
			local theta = i * 0.48
			local r = 0.34 + i * 0.067
			local cf = face * turn(0, 0, theta) * at(r, 0, 0)
			part(cf, v(0.47 + i * 0.018, 0.17 + i * 0.032, 1.44), bone:Lerp(rock, (i % 3) * 0.06))
		end
		oval(face, v(0.58, 0.58, 1.85), tint, neon)
		for i = 1, 8 do
			part(
				radial(i, 8) * at(0, 0.53, 1.4) * turn(0.58, 0, 0.3),
				v(0.85, 1.1 + (i % 3) * 0.25, 0.7),
				rock:Lerp(accent, 0.15 * (i % 3))
			)
		end
	elseif kind == 2 then
		-- Two whorls of cupped leaves framing a luminous seed.
		oval(center, v(2.04, 2.66, 2.04), tint, Enum.Material.SmoothPlastic)
		oval(center, v(2.38, 3.03, 2.38), accent, Enum.Material.Glass).Transparency = 0.46
		for i = 1, 7 do
			local cf = radial(i, 7)
			oval(cf * at(0, 1.34, 0.96) * turn(0.43, 0, 0.21), v(1.1, 2.42, 0.55), accent:Lerp(rock, 0.4))
			oval(cf * at(0, 0.94, 1.35) * turn(1.01, 0, 0.19), v(0.85, 1.94, 0.38), accent)
			oval(cf * at(0, 1.76, 1.39), v(0.23, 0.23, 0.23), tint, neon)
		end
	else
		-- Inclined orbital paths encircle a twin DNA spiral.
		oval(center, v(2.85, 2.85, 2.85), tint, Enum.Material.Glass).Transparency = 0.72
		for i = -4, 4 do
			local rung = center * turn(0, i * 0.61, 0) * at(0, i * 0.24, 0)
			part(rung, v(1.09, 0.065, 0.065), accent, neon, orbit)
			for _, side in { -1, 1 } do
				part(rung * at(side * 0.54, 0, 0), v(0.3, 0.3, 0.3), side == 1 and tint or white, neon, orbit).Shape =
					Enum.PartType.Ball
			end
		end
		for i = 1, 16 do
			local cf = center * turn(0.67, 0, 0) * radial(i, 16) * at(0, 0, 1.82)
			part(cf, v(0.69, 0.08, 0.1), i % 4 == 0 and white or tint, neon, orbit)
		end
	end
	for i = 1, 4 do
		part(
			center * radial(i, 4) * at(0, (-1) ^ i * 0.63, 2.03) * turn(0.7, 0, 0.8),
			v(0.22, 0.22, 0.22),
			tint,
			neon,
			orbit
		)
	end
	orbit.WorldPivot = base * center
	local source = part(center, v(0.15, 0.15, 0.15), tint)
	source.Transparency = 1
	K.new("ParticleEmitter", source, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(tint, white),
		LightEmission = 0.85,
		Rate = 5,
		Lifetime = NumberRange.new(0.65, 1.3),
		Speed = NumberRange.new(1.4, 2.6),
		Size = NumberSequence.new(0.48, 0),
		SpreadAngle = Vector2.new(65, 65),
	})
	local gui = K.new("BillboardGui", source, {
		Adornee = source,
		Size = UDim2.new(6, 32, 1.65, 16),
		StudsOffsetWorldSpace = v(0, 2.87, 0),
		LightInfluence = 0,
		MaxDistance = 39,
		AlwaysOnTop = false,
	})
	local title = K.label(gui, node:GetAttribute("Title"), 0, 0, 0, 0, 24)
	title.Size = UDim2.fromScale(1, 0.54)
	local grade = K.label(gui, rarity.name, 0, 0, 0, 0, 20, tint)
	grade.Size = UDim2.fromScale(1, 0.46)
	grade.Position = UDim2.fromScale(0, 0.54)
	model.Parent = workspace
	local phase = node.Position.X
	return {
		model = model,
		label = gui,
		orbit = orbit,
		pivot = base * center,
		phase = phase,
		rank = rank,
		kind = kind,
		title = title.Text,
	}
end

local function remove(node)
	if visible[node] then
		visible[node].model:Destroy()
		visible[node] = nil
	end
end
tags:GetInstanceRemovedSignal("Specimen"):Connect(remove)

local nextCheck = 0
game:GetService("RunService").PreRender:Connect(function()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local now = os.clock()
	local eye = camera.CFrame.Position
	if now >= nextCheck then
		nextCheck = now + 0.15
		for _, node in tags:GetTagged("Specimen") do
			local owner = node:GetAttribute("Researcher")
			if owner and owner ~= game.Players.LocalPlayer.UserId then continue end
			local distance = (node.Position - eye).Magnitude
			local entry = visible[node]
			if entry then entry.label.Enabled = not node:GetAttribute("Collecting") end
			if
				entry
				and (
					distance > 110
					or not node:GetAttribute("Available")
					or entry.rank ~= node:GetAttribute("Rarity")
					or entry.title ~= node:GetAttribute("Title")
					or entry.kind ~= node:GetAttribute("Kind")
				)
			then
				remove(node)
			elseif not entry and distance < 100 and node:GetAttribute("Available") then
				visible[node] = build(node)
			end
		end
	end
	for node, entry in visible do
		local d = (node.Position - eye).Magnitude
		if d < 70 then
			local t = now + entry.phase
			entry.orbit:PivotTo(entry.pivot * at(0, 0.19 * math.sin(t * 2.2), 0) * turn(0, t * 1.3, 0))
		end
	end
end)
