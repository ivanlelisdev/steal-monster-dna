local RunService = game:GetService("RunService")
local v, at, turn = Vector3.new, CFrame.new, CFrame.Angles
local tau = math.pi * 2
local colors = {
	{ "BBFF28", "735036" },
	{ "FFCE43", "D5833B" },
	{ "63EEFF", "217FDB" },
	{ "FF710C", "DE1D0C" },
	{ "ADFF00", "319A27" },
}

return function(zone, ground, started)
	if workspace:GetServerTimeNow() - started >= 1.6 then
		return
	end
	local glow, stone = Color3.fromHex(colors[zone][1]), Color3.fromHex(colors[zone][2])
	local folder = Instance.new("Folder")
	folder.Name = "GuardianArrival"
	folder.Parent = workspace
	local function piece(shape, color, material)
		local p = Instance.new("Part")
		p.Anchored = true
		p.CanTouch, p.CanQuery, p.CanCollide, p.CastShadow = false, false, false, false
		p.Color, p.Material, p.Shape = color, material, shape
		p.Transparency = 1
		p.CFrame = ground
		p.Parent = folder
		return p
	end
	local block, ball, wedge = Enum.PartType.Block, Enum.PartType.Ball, Enum.PartType.Wedge
	local neon, solid = Enum.Material.Neon, Enum.Material.SmoothPlastic
	local hub = piece(ball, glow, neon)
	hub.Size = Vector3.one * 0.1
	hub.CFrame = ground * at(0, 1, 0)
	local light = Instance.new("PointLight", hub)
	light.Color, light.Range = glow, 20
	local sparks = Instance.new("ParticleEmitter")
	sparks.Rate = 0
	sparks.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	sparks.Color = ColorSequence.new(Color3.new(1, 1, 1), glow)
	sparks.Speed = NumberRange.new(12, 30)
	sparks.SpreadAngle = Vector2.new(78, 78)
	sparks.Acceleration = v(0, -45, 0)
	sparks.Drag = 1.6
	sparks.Size = NumberSequence.new(0.84, 0)
	sparks.Lifetime = NumberRange.new(0.28, 0.65)
	sparks.LightEmission = 0.8
	sparks.Parent = hub

	local dust = Instance.new("ParticleEmitter")
	dust.Rate = 0
	dust.Texture = "rbxasset://textures/particles/smoke_main.dds"
	dust.Color = ColorSequence.new(stone, glow)
	dust.Size = NumberSequence.new(2.5, 6)
	dust.Transparency = NumberSequence.new(0.28, 1)
	dust.Rotation = NumberRange.new(0, 360)
	dust.RotSpeed = NumberRange.new(-110, 110)
	dust.Lifetime = NumberRange.new(0.54, 0.85)
	dust.Speed = NumberRange.new(16, 33)
	dust.Drag = 3
	dust.SpreadAngle = Vector2.new(360, 360)
	dust.Squash = NumberSequence.new(-0.45)
	dust.Parent = hub
	local marks, debris, rim = {}, {}, {}
	for i = 1, 16 do
		rim[i] = piece(block, glow, neon)
		marks[i] = piece(zone == 5 and ball or block, glow, neon)
		debris[i] = piece(
			({ block, block, wedge, ball, ball })[zone],
			i % 3 == 0 and glow or stone,
			i % 3 == 0 and neon or solid
		)
	end
	local burst = false
	local connection
	connection = RunService.PreRender:Connect(function()
		local t = workspace:GetServerTimeNow() - started
		if t >= 1.6 then
			connection:Disconnect()
			folder:Destroy()
			return
		end
		local u = math.clamp(t / 0.72, 0, 1)
		local f = math.max(0, (t - 0.72) / 0.88)
		local wave = 1 - (1 - f) ^ 3
		if t >= 0.72 and not burst then
			burst = true
			sparks:Emit(56)
			dust:Emit(42)
		end
		light.Brightness = burst and 7 * (1 - wave) or u * 2
		for i, mark in marks do
			local a = i * tau / 16
			local side = i % 2 == 0 and 1 or -1
			local h = 0.55 + i * 7 % 13 / 15
			local ray = ground * turn(0, a, 0)
			local shock = rim[i]
			local radius = if burst then 5 + 13 * wave else 8 - 3 * u
			shock.CFrame = ray * at(0, 0.34, radius)
			shock.Size = v(radius * 0.4, 0.14, if burst then 1.05 - wave else 0.15)
			shock.Transparency = if burst then f ^ 0.6 else 0.7 - 0.5 * u
			local p = debris[i]
			local lift = 4 * f * (1 - f)
			local r = 7 - 4 * u + 10 * wave
			mark.Transparency = 0.12 + 0.88 * wave
			mark.CFrame = ray * at(0, 0.22, r)
			mark.Size = v(r * 0.36, 0.1, 0.32)
			p.Transparency = math.max(0, 4 * f - 3)
			if zone == 1 then
				-- Twin knuckle impacts fracture the ground and throw turf outwards.
				local fist = ground * at(side * 4, 0, -4) * turn(0, a, 0)
				mark.CFrame = fist * at(0, 0.15, 2.3 - u + 3 * wave)
				mark.Size = v(0.16, 0.12, 0.4 + 2.5 * wave)
				p.Size = v(0.85, 1.1, 1.45) * h
				p.CFrame = fist * at(0, -1.4 + 1.4 * u + lift * 4 * h, 2.2 + 10 * f) * turn(a + 8 * f, 0, a)
			elseif zone == 2 then
				-- Counter-rotating sand streams open into a sun behind the shoulders.
				p.Size = v(1.6, 0.28, 0.62) * h
				p.CFrame = ray * turn(0, side * (6 * u + f), 0) * at(0, (i % 8) * u + lift * 2, 7 - 2 * u + 6 * f)
				mark.CFrame = ground * at(0, 6 * u, 3) * turn(0, 0, a + t) * at(0, 7 * u + 5 * wave, 0)
				mark.Size = v(0.3, 0.2 + u * h * 2, 0.22)
			elseif zone == 3 then
				local height = 0.1 + 8 * h * math.clamp(2 * u - i % 4 * 0.32, 0, 1)
				p.Size = v(1.3, height, 1.4) * (1 - 0.94 * wave)
				p.CFrame = ray * at(0, height * 0.37 + lift * 5 * h, 7 + 6 * f) * turn(0.32 + 5 * f, 0, 0)
			elseif zone == 4 then
				-- Paired flame fronts trace the dive, then peel out from the wings.
				local z = math.floor((i - 1) / 2)
				local wake = ground * at(side * (5 + 0.5 * z + 5 * wave), 0.3, z * 1.55 + 9 * (1 - u) - 3 * wave)
				mark.CFrame = wake
				mark.Size = v(0.54, 0.14, 2)
				p.Size = v(1.25, 0.1 + u * h * 4, 1.6) * (1 - 0.88 * f)
				p.CFrame = wake * at(0, u + lift * 4 * h, 0) * turn(0.65, 0, -side * wave)
			else
				local jet = 0.2 + h * (u + 10 * wave * (1 - f))
				mark.CFrame = ray * at(0, jet / 2, 7 + wave)
				mark.Size = v(1.5, jet, 1.5)
				p.Size = Vector3.one * h * (1.3 - f)
				p.CFrame = ray * at(0, jet + lift * h * 3, 7 + 6 * f)
			end
		end
	end)
end
