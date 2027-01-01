local colors = {
	"29EEFF",
	"CFFF46",
	"FFAB26",
	"FF653C",
	"43E6FF",
	"82DAFF",
	"FF610E",
	"A6FF19",
	"21CEFF",
	"AB77FF",
	"FFE27F",
	"CE61FF",
}
local v = Vector3.new
local tau = 2 * math.pi
local function marker(model, name)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = v(0.1, 0.1, 0.1)
	p.Transparency = 1
	p.Anchored = true
	p.CanQuery = false
	p.CanTouch = false
	p.CanCollide = false
	p.CastShadow = false
	p.Parent = model
	return p
end
local function socket(parent, pos)
	local a = Instance.new("Attachment")
	a.Position = pos
	a.Parent = parent
	return a
end
local function link(a, b, color, width)
	local beam = Instance.new("Beam")
	beam.Attachment0 = a
	beam.Attachment1 = b
	beam.Width0 = width
	beam.Width1 = width
	beam.FaceCamera = true
	beam.LightEmission = 0.85
	beam.Color = ColorSequence.new(color)
	beam.Parent = a
	return beam
end
local function lens(parent, color)
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = 5
	light.Parent = parent
	return light
end
local function motes(parent, color, texture, size)
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/" .. texture .. ".dds"
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.35, size),
		NumberSequenceKeypoint.new(1, 0),
	})
	e.Color = ColorSequence.new(color)
	e.LightEmission = 0.8
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.32, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Speed = NumberRange.new(0.7, 1.8)
	e.SpreadAngle = Vector2.new(24, 24)
	e.Lifetime = NumberRange.new(1, 2)
	e.Rate = 0
	e.Parent = parent
	return e
end
return function(anchor, model, p)
	local n = p.level
	local tint = Color3.fromHex(colors[n])
	-- Studio's textured Neon dims the helix. Keep the palette on the casing and glass.
	for _, part in model:GetChildren() do
		if part.Name:find("_Chamber_Glow_") then
			part.TextureID = ""
			part.Color = tint
		end
	end
	local origin = marker(model, "Sources")
	origin.CFrame = anchor.CFrame
	local actions = {}
	local function animate(f)
		table.insert(actions, f)
	end
	for i, x in p.tubes do
		local scan = marker(model, "Scan" .. i)
		local beams = {}
		for j = 0, 3 do
			local a = j * tau / 4
			local point = socket(scan, v(2.19 * math.cos(a), 0, 2.19 * math.sin(a)))
			point.Axis = v(-math.sin(a), 0, math.cos(a))
		end
		local points = scan:GetChildren()
		for j, a in points do
			local beam = link(a, points[j % 4 + 1], tint, 0.075)
			beam.CurveSize0 = 1.21
			beam.CurveSize1 = 1.21
			beam.Segments = 9
			table.insert(beams, beam)
		end
		local glow = lens(scan, tint)
		local bubbles =
			motes(socket(origin, v(x, 2.55, -16)), Color3.fromRGB(149, 255, 255), "explosion01_shockwave_main", 0.28)
		bubbles.Speed = NumberRange.new(1.6, 2.4)
		bubbles.SpreadAngle = Vector2.new(12, 12)
		animate(function(t, q)
			local job = anchor:GetAttribute("Job" .. i)
			local busy = job and job > t
			local u = (t * 0.5 + i * 0.19) % 1
			local h = if busy then 2.8 + 5 * u elseif job then 7.85 else 2.65
			scan.CFrame = origin.CFrame * CFrame.new(x, h, -16)
			glow.Enabled = q >= 2
			glow.Brightness = if busy then 1.5 else 0.28
			bubbles.Rate = q * (if busy then 4 else 0.55)
			for _, beam in beams do
				beam.Enabled = q > 0
				beam.Transparency =
					NumberSequence.new(if busy then 1 - 0.95 * math.sin(u * math.pi) elseif job then 0.12 else 0.78)
			end
		end)
	end
	local sources = { { x = -p.gate, z = -24 }, { x = p.gate, z = -24 } }
	for _, post in p.posts do
		if post.z == -24 then
			table.insert(sources, post)
		end
	end
	for i, a in sources do
		local gate = i <= 2
		local y = if gate then 6.6 else 5.76
		local pos = v(a.x, y, -24)
		if n == 1 then
			pos = v(a.x, if gate then 3.55 else 2.91, -25.6)
		elseif n == 3 then
			pos = v(a.x, if gate then 4 else 6.5, -25)
		elseif n == 7 then
			pos = v(a.x, 2, -25.5)
		elseif n == 9 then
			pos += v(0, 1.8, 0)
		elseif n >= 10 then
			pos += v(0, 1.2, 0)
		end
		local point = socket(origin, pos)
		local light = lens(point, tint)
		local mist = n == 8 or n == 6
		local dust = motes(
			point,
			tint,
			if mist then "smoke_main" elseif n == 5 then "explosion01_shockwave_main" else "sparkles_main",
			if mist then 2.4 elseif n == 5 then 0.38 else 0.58
		)
		if n == 6 then
			dust.Acceleration = v(0.36, -2, 0)
		end
		if n == 2 then
			dust.SpreadAngle = Vector2.new(100, 100)
		end
		local arc
		if n == 9 then
			arc = link(socket(origin, pos), point, tint, 0.06)
		end
		animate(function(t, q)
			local u = (t * 0.5 - i * 0.16) % 1
			local r = tau * u
			if n == 10 or n == 12 then
				point.Position = pos + v(1.93 * math.cos(r), 0.64 * math.sin(r), 1.93 * math.sin(r))
			elseif n == 9 then
				point.Position = pos + v(1.6 * math.sin(3 * r), 0.42 + 0.29 * math.cos(9 * r), 0.65 * math.cos(3 * r))
				arc.Enabled = q >= 2
				arc.CurveSize0 = 0.5 * math.sin(13 * r)
				arc.CurveSize1 = 0.47 * math.cos(11 * r)
			elseif n == 3 and not gate then
				point.Position = pos + v(0.65 * math.cos(r * 3), 0, 0.65 * math.sin(r * 3))
			end
			light.Enabled = q == 3 or (gate and q >= 2)
			light.Brightness = 0.28 + 1.25 * (0.5 + 0.5 * math.cos(r * (if n == 3 then 3 else 1))) ^ 3
			dust.Rate = if n == 1 or n == 3 or n == 4 then 0 else q * (if mist then 1.5 else 1)
		end)
	end
	if n == 4 or n == 7 or n == 9 then
		for i, span in p.spans do
			if span.z ~= -24 then
				continue
			end
			for _, height in { 1.9, 4 } do
				local start = socket(origin, v(0, 0, 0))
				local finish = socket(origin, v(0, 0, 0))
				local streak = link(start, finish, tint, 0.14)
				streak.Width0 = 0.01
				animate(function(t, q)
					local u = (t * 1.5 - i * 0.29) % 1
					local center = v(span.x, height, -24.77)
					finish.Position = center + v((u - 0.5) * (span.length - 2), 0, 0)
					start.Position = finish.Position - v(1.39 * math.sin(u * math.pi), 0, 0)
					streak.Enabled = q > 0
				end)
			end
		end
	end
	return function(t, q)
		for _, run in actions do
			run(t, q)
		end
	end
end
