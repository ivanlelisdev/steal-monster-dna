local Tween = game:GetService("TweenService")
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

-- Four cubic quarter arcs. Reuse the wave between strikes and tween past the final flight.
local function wave(parent)
	local hub = bead(parent, 0.1)
	hub.Transparency = 1
	local points, arcs = {}, {}
	for i = 1, 4 do
		local point = Instance.new("Attachment", hub)
		point.CFrame = CFrame.Angles(0, i * math.pi/2, 0)
		points[i] = point
	end
	for i, point in points do
		local arc = Instance.new("Beam", point)
		arc.Attachment0, arc.Attachment1 = point, points[i%4 + 1]
		arc.FaceCamera = true
		arc.LightEmission = 0.65
		arc.Segments = 10
		arc.Enabled = false
		arcs[i] = arc
	end
	return function(cf, color, radius, duration, rainbow)
		hub.CFrame = cf
		local ease = TweenInfo.new(duration, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		for i, point in points do
			local normal = -point.CFrame.LookVector
			point.Position = normal * 0.72
			Tween:Create(point, ease, {Position = normal * radius}):Play()
			local arc = arcs[i]
			arc.Enabled = true
			arc.Color = rainbow and ColorSequence.new(Color3.fromHSV((i-1)/4,0.8,1), Color3.fromHSV(i/4,0.8,1)) or ColorSequence.new(color)
			arc.Width0, arc.Width1 = 0.17, 0.17
			arc.CurveSize0, arc.CurveSize1 = 0.398, 0.398
			local handle = radius * 0.552285
			Tween:Create(arc, ease, {CurveSize0 = handle, CurveSize1 = handle, Width0 = 0, Width1 = 0}):Play()
		end
	end
end

-- Reuse twelve accents behind the vial. Keep the center clear for the spinning DNA.
local function crown(parent)
	local pieces = {}
	local v, at, turn = Vector3.new, CFrame.new, CFrame.Angles
	local lastTier
	return function(plane, tier, color, size, t, finish)
		if finish or tier == 1 then
			for _, p in pieces do p.Transparency = 1 end
			return
		end
		local back = plane * at(0, 0, -0.8 * size)
		local previous
		for i = 1, 12 do
			local p = pieces[i]
			if not p then
				p = bead(parent, 0.1)
				pieces[i] = p
			end
			if tier ~= lastTier then
				p.Shape = if tier == 6 or tier == 14 then Enum.PartType.Block
					elseif tier == 8 or tier == 11 then Enum.PartType.Wedge else Enum.PartType.Ball
			end
			local side, j = if i <= 6 then -1 else 1, (i-1)%6
			local a = i * math.pi / 6 + t * 2
			local u = (i * 0.618 + t) % 1
			local x, y, w, h, tilt = math.cos(a), math.sin(a), 0.1, 0.1, 0
			local tint = color
			local alpha = 0.22
			if tier == 2 then
				x, y = side*(1.1 + 0.15*math.sin(a)), 0.7*math.cos(j*0.34 + t*4)
				w, h = 0.03+j*0.02, 0.03+j*0.02
			elseif tier == 3 then
				x, y = side * 1.12, (math.floor(j/2)-1)*0.9
				h, tilt = 0.28 + 0.24*math.sin(t*6+y), (j%2)*math.pi/2
			elseif tier == 4 or tier == 7 then
				local fire = tier == 7
				x = side * (0.95 + 0.32*math.sin(a))
				y = (u-0.5) * (fire and 2.2 or -2.8)
				h, w = if fire then 0.8*(1-u) + 0.1 else 0.19, if fire then 0.25 else 0.08
				alpha, tilt = (2*u-1)^2, math.sin(a)*0.4
				if fire then tint = Color3.fromRGB(255, 176, 29):Lerp(color, u) end
			elseif tier == 5 or tier == 12 then
				local radius = if tier == 12 then 1.1 + 0.6*(1-u) else 1.48
				x, y = x*radius, y*0.45 + side*0.32*x
				w, h, tilt = 0.62, 0.065, side*0.32
				if tier == 12 and i%2 == 0 then tint = Color3.fromHex("150924") end
			elseif tier == 6 or tier == 14 then
				local fracture = tier == 14
				local jitter = math.noise(j*0.78, math.floor(t*12), side*0.36)
				if j == 0 then previous = v(side*0.95, if fracture then 0 else -1.2, 0) end
				local edge = if fracture then v(side*(1.1+j*0.25), jitter+side*j*0.12, 0)
					else v(side*(1.1+0.75*jitter), -0.8+j*0.4, 0)
				local mid, delta = (previous+edge)*0.5, edge-previous
				x, y, h, tilt = mid.X, mid.Y, delta.Magnitude+0.045, -math.atan2(delta.X,delta.Y)
				w = if fracture then 0.13-j*0.018 else 0.055
				if fracture and i%2 == 0 then tint = Color3.fromHex("FF409B") end
				previous = edge
			elseif tier == 8 then
				x, y = x*1.55, y*1.5
				w, h, tilt = 0.16, 0.28 + u*0.28, a-math.pi/2
			elseif tier == 9 or tier == 10 then
				local radius = if tier == 9 then 1.5 else 1.05 + j*0.14
				x, y = x*radius, y*radius*0.78
				w, h, tilt = if tier == 9 then 0.75 else 0.1+j*0.04, 0.11, a+math.pi/2
				tint = if tier == 9 then Color3.fromHSV(i/12,0.88,1) else color:Lerp(white,u)
			elseif tier == 11 then
				x, y = side*(0.92+j*0.18), j*0.13 + math.sin(t*6)*j*0.045
				w, h, tilt = 0.19, 1.08-j*0.09, -side*0.55
				tint = color:Lerp(white,j/6)
			elseif tier == 13 then
				x, y = x*(1+u), y*(1+u)
				h, tilt, alpha = 0.85-u*0.75, a-math.pi/2, u
			end
			p.Size = v(w,h,0.07)*size
			p.CFrame = back * at(x*size,y*size,0) * turn(0,0,tilt)
			p.Color, p.Transparency = tint, alpha
		end
		lastTier = tier
	end
end

return function(parent)
	local ripple, shock = wave(parent), wave(parent)
	local accents = crown(parent)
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
		tail.Lifetime = 0.24
		tail.MinLength = 0.02
		tail.WidthScale = NumberSequence.new(1, 0)
		tail.Transparency = NumberSequence.new(0.12, 1)
		local veil = tail:Clone()
		veil.Name = "Veil"
		veil.WidthScale = NumberSequence.new(3.4, 0)
		veil.Transparency = NumberSequence.new(0.72, 1)
		veil.Parent = star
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
	return function(origin, center, color, progress, time, milestone, finish, size, turn, tier, evolved)
		local rotation = turn + 2 * time
		local hot = tier == 9 or tier == 14
		local lift = 1.2 * size * math.sin(time*4.7)
		local radius = (1.12 * size + math.max(0, 1-(time-pulse)*5)*0.28) * (finish and 0.5 or 1)
		local ribbon = ColorSequence.new(white, color)
		for i, star in orbit do
			local phase = rotation + math.pi*i
			star.Position = center + Vector3.new(math.cos(phase)*radius, (i == 1 and lift or -lift) + math.sin(phase)*0.27, math.sin(phase)*radius)
			star.Color = color:Lerp(white, 0.65)
			if hot then ribbon = ColorSequence.new(Color3.fromHSV(time%1, 0.8, 1), Color3.fromHSV((time+0.5)%1, 0.8, 1)) end
			star.Trail.Color, star.Veil.Color = ribbon, ribbon
		end
		if launched then return end
		local plane = CFrame.new(center) * workspace.CurrentCamera.CFrame.Rotation
		accents(plane, tier, color, size, time, finish)
		aura.Color = ColorSequence.new(color)
		anchor.Position = center
		if finish or milestone or evolved then
			pulse = time
			local tint = ColorSequence.new(white, color)
			ripple(plane * CFrame.Angles(0.55, 0, 0), color, finish and 5.4 or 2.5 * size, finish and 0.32 or 0.24, hot)
			if finish or evolved then
				shock(plane * CFrame.Angles(1.52, 0, 0), white, 4.1, 0.42, hot)
			end
			if hot then
				tint = ColorSequence.new({
					ColorSequenceKeypoint.new(0, white), ColorSequenceKeypoint.new(0.25, Color3.fromRGB(57,245,255)),
					ColorSequenceKeypoint.new(0.6, Color3.fromRGB(255,67,201)), ColorSequenceKeypoint.new(1, Color3.fromRGB(255,220,54)),
				})
			end
			sparks.Color, rays.Color = tint, tint
			sparks.Speed = NumberRange.new(5, finish and 26 or 11)
			rays.Speed = NumberRange.new(10, finish and 36 or 17)
			sparks:Emit(finish and 45 or evolved and 32 or 12)
			rays:Emit(finish and 24 or evolved and 16 or 6)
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
			Tween:Create(flash, TweenInfo.new(0.3), {Brightness = 0}):Play()
			return
		end

		local delta = center - origin
		local length = delta.Magnitude
		local axis = length > 0.001 and delta.Unit or Vector3.zAxis
		local right = axis:Cross(math.abs(axis.Y) > 0.98 and Vector3.xAxis or Vector3.yAxis).Unit
		local up = axis:Cross(right)
		local angle = turn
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
