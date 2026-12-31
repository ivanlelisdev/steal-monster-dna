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

local Arrival = { hit = require(game.ReplicatedStorage.Shared.Config).guardianHit }

function Arrival.start(zone, ground, started, model)
	local hit = Arrival.hit[zone]
	local span = ({ 8, 9, 9, 16, 15 })[zone]
	if script.Parent:GetAttribute("Effects") == false or workspace:GetServerTimeNow() - started >= hit + 0.88 then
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
	light.Color, light.Range = glow, span * 2.5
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
	local halo = Instance.new("ParticleEmitter")
	halo.Rate = 0
	halo.Texture = "rbxasset://textures/particles/explosion01_shockwave_main.dds"
	halo.Speed = NumberRange.new(0)
	halo.Lifetime = NumberRange.new(0.31)
	halo.Color, halo.LightEmission = sparks.Color, 1
	halo.Size = NumberSequence.new(span, span * 3.6)
	halo.Transparency = NumberSequence.new(0.22, 1)
	local center = Instance.new("Attachment", hub)
	center.Position = v(0, span * 0.55, 3)
	halo.Parent = center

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
	-- Launch from the perimeter so the torso never hides the entire impact.
	local vents = {}
	for i = 1, 8 do
		local outlet = Instance.new("Attachment", hub)
		local angle = i * tau / 8
		outlet.CFrame = turn(0, angle, 0) * at(0, 0, span * 0.83) * turn(1.14, 0, 0)
		local spray = dust:Clone()
		if zone == 4 then
			spray.Texture = "rbxasset://textures/particles/fire_main.dds"
			spray.LightEmission = 0.85
			spray.Acceleration = v(0, 38, 0)
		elseif zone == 5 then
			spray.Acceleration = v(0, 21, 0)
			spray.LightEmission = 0.32
		end
		spray.SpreadAngle = Vector2.new(26, 26)
		spray.Speed = NumberRange.new(24, 44)
		spray.Size = NumberSequence.new(1.8, 5.5)
		spray.Transparency = NumberSequence.new(0.52, 1)
		spray.Parent = outlet
		vents[i] = spray
	end
	-- Tapered streaks follow the actual limb motion and expire after contact.
	local trails = {}
	local function streak(part)
		local trail = Instance.new("Trail")
		local a, b = Instance.new("Attachment", part), Instance.new("Attachment", part)
		a.Position, b.Position = v(-0.64, 0, 0), v(0.64, 0, 0)
		trail.Attachment0, trail.Attachment1 = a, b
		trail.FaceCamera, trail.LightEmission, trail.Lifetime = true, 1, 0.14
		trail.Color = sparks.Color
		trail.WidthScale = NumberSequence.new(1, 0)
		trail.Transparency = NumberSequence.new(0.12, 1)
		trail.Parent = folder
		table.insert(trails, trail)
	end
	local burst, traced = false, false
	local connection
	connection = RunService.PreRender:Connect(function()
		local t = workspace:GetServerTimeNow() - started
		if not model.Parent or t >= hit + 0.88 or script.Parent:GetAttribute("Effects") == false then
			for _, trail in trails do
				if trail.Attachment0 then trail.Attachment0:Destroy() end
				if trail.Attachment1 then trail.Attachment1:Destroy() end
			end
			connection:Disconnect()
			folder:Destroy()
			return
		end
		local skin = model:FindFirstChild("Sculpt")
		if not traced and skin and t < hit then
			traced = true
			for _, part in skin:GetChildren() do
				if part.Name:match("^Arm") or part.Name:match("^Wing") or part.Name == "Left" or part.Name == "Right" then
					streak(part)
				end
			end
		end
		local u = math.clamp(t / hit, 0, 1)
		local f = math.max(0, (t - hit) / 0.88)
		local wave = 1 - (1 - f) ^ 3
		if t >= hit and not burst then
			for _, trail in trails do trail.Enabled = false end
			for _, spray in vents do spray:Emit(4) end
			burst = true
			halo:Emit(1)
			local tier = script.Parent:GetAttribute("Graphics") or 3
			sparks:Emit(14 * 2^(tier-1))
			dust:Emit(3*tier+1)
			local sound = Instance.new("Sound")
			sound.SoundId = if zone == 5 then "rbxasset://sounds/impact_water.mp3" else "rbxasset://sounds/impact_explosion_03.mp3"
			sound.PlaybackSpeed = ({ 0.78, 0.92, 1.12, 0.72, 0.65 })[zone]
			sound.Volume = if script.Parent:GetAttribute("Sound") == false then 0 else 0.55
			sound.RollOffMaxDistance = 72
			sound.Parent = hub
			sound:Play()
		end
		local kick = math.max(0, 1 - (t - hit) / 0.23)
		local camera = workspace.CurrentCamera
		if burst and kick > 0 and camera and camera.CameraType == Enum.CameraType.Custom and script.Parent:GetAttribute("Shake") ~= false then
			local strength = kick^2 * math.clamp(1 - (camera.CFrame.Position - ground.Position).Magnitude / 56, 0, 1)
			camera.CFrame *= at(0, 0.33 * math.sin(19 * kick) * strength, 0.48 * strength)
		end
		light.Brightness = burst and 12 * kick^2 + 2 * (1 - wave) or u * 2
		for i, mark in marks do
			local a = i * tau / 16
			local side = i % 2 == 0 and 1 or -1
			local h = 0.55 + i * 7 % 13 / 15
			local ray = ground * turn(0, a, 0)
			local shock = rim[i]
			local radius = if burst then span + 15 * wave else span + 5 * (1 - u)^2
			shock.CFrame = ray * at(0, 0.34, radius)
			shock.Size = v(radius * 0.4, 0.14, if burst then 1.55 - 1.48 * wave else 0.15)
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
				local fist = ground * at(side * 4.8, 0, -4) * turn(0, a, 0)
				mark.CFrame = fist * at(0, 0.15, 2.3 - u + 3 * wave)
				mark.Size = v(0.16, 0.12, 0.4 + 5.5 * wave)
				p.Size = v(0.85, 1.1, 1.45) * h
				p.CFrame = fist * at(0, -1.4 + 1.4 * u + lift * 7 * h, 2.2 + 14 * f) * turn(a + 8 * f, 0, a)
			elseif zone == 2 then
				-- Counter-rotating sand streams open into a sun behind the shoulders.
				p.Size = v(1.6, 0.28, 0.62) * h
				p.CFrame = ray * turn(0, side * (6 * u + f), 0) * at(0, (i % 8) * u + lift * 2, 11 - 3 * u + 8 * f)
				mark.CFrame = ground * at(0, 9 * u, 3) * turn(0, 0, a + t) * at(0, 10 * u + 5 * wave, 0)
				mark.Size = v(0.3, 0.2 + u * h * 2, 0.22)
			elseif zone == 3 then
				local height = 0.1 + 11 * h * math.clamp(2 * u - i % 4 * 0.32, 0, 1)
				p.Size = v(1.3, height, 1.4) * (1 - 0.94 * wave)
				p.CFrame = ray * at(0, height * 0.37 + lift * 5 * h, span + 9 * f) * turn(0.32 + 5 * f, 0, 0)
			elseif zone == 4 then
				-- Paired flame fronts trace the dive, then peel out from the wings.
				local z = math.floor((i - 1) / 2)
				local wake = ground * at(side * (10 + 1.2 * z + 6 * wave), 0.3, z * 1.55 + 9 * (1 - u) - 3 * wave)
				mark.CFrame = wake
				mark.Size = v(0.54, 0.14, 2)
				p.Size = v(1.25, 0.1 + u * h * 8, 1.6) * (1 - 0.88 * f)
				p.CFrame = wake * at(0, u + lift * 4 * h, 0) * turn(0.65, 0, -side * wave)
			else
				local jet = 0.2 + h * (u + 14 * wave * (1 - f))
				mark.CFrame = ray * at(0, jet / 2, span + wave)
				mark.Size = v(1.5, jet, 1.5)
				p.Size = Vector3.one * h * (1.3 - f)
				p.CFrame = ray * at(0, jet + lift * h * 3, span + 9 * f)
			end
		end
	end)
end

return Arrival
