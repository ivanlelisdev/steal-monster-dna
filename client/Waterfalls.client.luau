-- The two streams in assets/biomes.py are five adjacent lanes each.
local zone = workspace:WaitForChild("Island"):WaitForChild("Zone1")
local lanes = {}
local v = Vector3.new
local function setup(sheet)
	if
		not sheet:IsA("BasePart")
		or math.abs(sheet.Size.X - 9) > 0.1
		or math.abs(sheet.Size.Z - 2.05) > 0.01
		or sheet.Size.Y < 25
	then
		return
	end
	local pos = sheet.Position
	if math.abs(math.abs(pos.X) - 56) > 0.01 then
		return
	end
	local side = math.sign(pos.X)
	local height = pos.Y + sheet.Size.Y / 2
	-- Extend past the grass shelf and remove coplanar overlaps between lanes.
	sheet.Size = v(11, sheet.Size.Y, 2)
	sheet.Position = pos - v(side, 0, 0)
	sheet.CastShadow = false
	local foam, highlight
	for _, p in zone:GetChildren() do
		if p:IsA("BasePart") and math.abs(p.Position.Z - pos.Z) < 0.01 then
			if math.abs(p.Position.X - side * 51) < 0.01 and p.Size.X < 0.4 then
				highlight = p
			end
			if math.abs(p.Position.X - side * 49) < 0.01 and p.Shape == Enum.PartType.Ball then
				foam = p
			end
		end
	end
	if not foam or not highlight then
		return
	end
	local crest = foam:Clone()
	crest.Color = sheet.Color
	crest.Size = v(3, 2.3, 2.6)
	crest.Position = v(side * 50.6, height - 0.68, pos.Z)
	crest.Parent = sheet
	local spray = Instance.new("ParticleEmitter")
	spray.Texture = "rbxasset://textures/whiteCircle.png"
	spray.Rate = 17
	spray.Lifetime = NumberRange.new(0.35, 0.65)
	spray.Speed = NumberRange.new(6, 12)
	spray.SpreadAngle = Vector2.new(56, 42)
	spray.Acceleration = v(-side * 9, -34, 0)
	spray.Size = NumberSequence.new(0.24, 0)
	spray.LightInfluence = 0
	spray.Parent = foam
	local mist = spray:Clone()
	mist.Texture = "rbxasset://textures/particles/smoke_main.dds"
	mist.Acceleration = v(-side * 4, 1, 0)
	mist.Speed = NumberRange.new(1, 3)
	mist.Size = NumberSequence.new(2, 4)
	mist.Transparency = NumberSequence.new(0.78, 1)
	mist.Rate = 6
	mist.Parent = foam
	local ripple = highlight:Clone()
	ripple.Material = Enum.Material.SmoothPlastic
	ripple.CastShadow = false
	ripple.Parent = sheet
	local streaks = {}
	for i = 1, 3 do
		local streak = i == 1 and highlight or highlight:Clone()
		streak.CastShadow = false
		streak.Transparency = 0.23
		streak.Parent = sheet
		streaks[i] = streak
	end
	table.insert(
		lanes,
		{
			sheet = sheet,
			ripple = ripple,
			height = height,
			side = side,
			z = pos.Z,
			foam = foam,
			streaks = streaks,
			spray = spray,
			mist = mist,
		}
	)
end
for _, p in zone:GetChildren() do
	setup(p)
end
game:GetService("RunService").Heartbeat:Connect(function()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local time = os.clock()
	for _, lane in lanes do
		local visible = lane.sheet.LocalTransparencyModifier < 1 and (camera.CFrame.Position - lane.foam.Position).Magnitude < 185
		if lane.spray.Enabled ~= visible then
			lane.spray.Enabled = visible
			lane.mist.Enabled = visible
		end
		if not visible then
			continue
		end
		local phase = time * 5 + lane.z
		local x = 49.5 + 0.24 * math.sin(phase)
		lane.sheet.Position = v(lane.side * (x + 5.5), lane.sheet.Position.Y, lane.z)
		local wave = (time * 0.82 + lane.z * 0.055) % 1
		lane.ripple.Position = v(lane.side * (48 - 6 * wave), 0.5, lane.z)
		lane.ripple.Size = v(0.24, 0.05, 1.9)
		lane.ripple.Transparency = 0.48 + 0.52 * wave
		lane.foam.Size = v(4 + 0.6 * math.sin(phase), 2.6 + 0.55 * math.cos(phase), 3)
		for i, p in lane.streaks do
			local t = (time * (0.66 + 0.03 * i) + lane.z * 0.137 + i / 3) % 1
			local y = lane.height * (1 - 0.35 * t - 0.65 * t * t)
			local length = math.max(0.05, math.min(3 + 6 * t, 2 * y, 2 * (lane.height - y)))
			p.Size = v(0.12, length, i == 2 and 0.45 or 0.22)
			p.Position = v(lane.side * (x - 0.11), y, lane.z + (i - 2) * 0.62)
		end
	end
end)
