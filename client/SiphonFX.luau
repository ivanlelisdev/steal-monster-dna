local white = Color3.new(1, 1, 1)

local function bead(parent, size)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.one * size
	p.Material = Enum.Material.Neon
	p.Anchored = true
	p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
	p.Parent = parent
	return p
end

return function(parent)
	local anchor = bead(parent, 0.1)
	anchor.Transparency = 1
	local flash = Instance.new("PointLight", anchor)
	flash.Range = 8
	flash.Brightness = 0
	local sparks = Instance.new("ParticleEmitter", anchor)
	sparks.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	sparks.Rate = 0
	sparks.LightEmission = 0.8
	sparks.LightInfluence = 0
	sparks.SpreadAngle = Vector2.new(180, 180)
	sparks.Lifetime = NumberRange.new(0.3, 0.58)
	sparks.Size = NumberSequence.new(1.22, 0)
	sparks.Drag = 4
	sparks.RotSpeed = NumberRange.new(-130, 130)
	local rays = sparks:Clone()
	rays.Texture = "rbxasset://textures/whiteCircle.png"
	rays.Orientation = Enum.ParticleOrientation.VelocityParallel
	rays.Squash = NumberSequence.new(-0.8)
	rays.Size = NumberSequence.new(0.27, 0)
	rays.RotSpeed = NumberRange.new(0)
	rays.Lifetime = NumberRange.new(0.18, 0.35)
	rays.Parent = anchor

	local orbit = {}
	for i = 1, 2 do
		local star = bead(parent, 0.21)
		local tail = Instance.new("Trail", star)
		tail.Attachment0 = Instance.new("Attachment", star)
		tail.Attachment1 = Instance.new("Attachment", star)
		tail.Attachment0.Position = Vector3.yAxis * 0.085
		tail.Attachment1.Position = -tail.Attachment0.Position
		tail.LightEmission = 0.85
		tail.FaceCamera = true
		tail.Lifetime = 0.19
		tail.MinLength = 0.02
		tail.WidthScale = NumberSequence.new(1, 0)
		tail.Transparency = NumberSequence.new(0.05, 1)
		orbit[i] = star
	end
	local aura = sparks:Clone()
	aura.Texture = "rbxasset://textures/particles/flare_main.dds"
	aura.LockedToPart = true
	aura.Speed = NumberRange.new(0)
	aura.Size = NumberSequence.new(4.7)
	aura.Transparency = NumberSequence.new(0.72, 1)
	aura.Lifetime = NumberRange.new(0.28)
	aura.Rate = 14
	aura.Parent = anchor

	local strands = {}
	for i = 1, 2 do
		local a = Instance.new("Attachment", anchor)
		local b = Instance.new("Attachment", anchor)
		local core = Instance.new("Beam", a)
		core.Attachment0, core.Attachment1 = a, b
		core.FaceCamera = true
		core.Segments = 14
		core.LightEmission = 0.7
		local glow = core:Clone()
		glow.Transparency = NumberSequence.new(0.77)
		glow.Parent = a
		local motes = {}
		for j = 1, 4 do
			motes[j] = bead(parent, 0.11 + 0.04 * j)
		end
		strands[i] = {a = a, b = b, core = core, glow = glow, motes = motes}
	end

	local launched, pulse = false, -1
	return function(origin, center, color, progress, time, milestone, finish)
		local rotation = time * (5 + progress*3)
		for i, star in orbit do
			local phase = rotation + math.pi*i
			local radius = (1.03 + 0.42*progress) * (finish and 0.55 or 1)
			star.Position = center + Vector3.new(math.cos(phase)*radius, math.sin(phase)*0.75, math.sin(phase)*radius)
			star.Color = color:Lerp(white, 0.65)
			star.Trail.Color = ColorSequence.new(white, color)
		end
		if launched then return end
		aura.Color = ColorSequence.new(color)
		anchor.Position = center
		if finish or milestone then
			pulse = time
			local tint = ColorSequence.new(white, color)
			if finish and progress == 1 then
				tint = ColorSequence.new({
					ColorSequenceKeypoint.new(0, white), ColorSequenceKeypoint.new(0.25, Color3.fromRGB(57,245,255)),
					ColorSequenceKeypoint.new(0.6, Color3.fromRGB(255,67,201)), ColorSequenceKeypoint.new(1, Color3.fromRGB(255,220,54)),
				})
			end
			sparks.Color, rays.Color = tint, tint
			sparks.Speed = NumberRange.new(5, finish and 26 or 11)
			rays.Speed = NumberRange.new(10, finish and 36 or 17)
			sparks:Emit(finish and 45 or 14)
			rays:Emit(finish and 24 or 6)
		end
		flash.Color = color
		flash.Brightness = 0.4 + progress + math.max(0, 1 - (time - pulse) * 6) * 2
		if finish then
			launched = true
			aura.Enabled = false
			for _, star in orbit do star.Transparency = 1 end
			for _, s in strands do
				s.core.Enabled, s.glow.Enabled = false, false
				for _, mote in s.motes do mote.Transparency = 1 end
			end
			game:GetService("TweenService"):Create(flash, TweenInfo.new(0.3), {Brightness = 0}):Play()
			return
		end

		local delta = center - origin
		local length = delta.Magnitude
		local axis = length > 0.001 and delta.Unit or Vector3.zAxis
		local right = axis:Cross(math.abs(axis.Y) > 0.98 and Vector3.xAxis or Vector3.yAxis).Unit
		local up = axis:Cross(right)
		local angle = time * (3 + progress * 2)
		local bow = (right * math.cos(angle) + up * math.sin(angle)) * math.min(length * 0.32, 2.2)
		local tint = ColorSequence.new(color, color:Lerp(white, 0.75))
		local halo = ColorSequence.new(color)
		for i, s in strands do
			-- Shared cubic handles keep incoming motes on the beam as both endpoints move.
			local handle = delta / 3 + bow * (i == 1 and 1 or -1)
			local tangent = handle.Magnitude > 0.001 and handle.Unit or axis
			s.a.Position, s.a.Axis, s.b.Axis = -delta, tangent, tangent
			for _, beam in {s.core, s.glow} do
				beam.CurveSize0, beam.CurveSize1 = handle.Magnitude, handle.Magnitude
				beam.Width0 = (0.075 + 0.07 * progress) * (beam == s.core and 1 or 4)
				beam.Width1 = beam.Width0 * 0.65
			end
			s.core.Color, s.glow.Color = tint, halo
			for j, mote in s.motes do
				local t = (time * (1.1 + progress * 0.4) + j / 4 + i / 8) % 1
				local u = 1 - t
				mote.Position = origin + delta * (t*t*(3-2*t)) + handle * (3*t*u*(u-t))
				mote.Color = color:Lerp(white, t)
				mote.Transparency = 1 - math.min(1, t * 7, u * 7)
			end
		end
	end
end
