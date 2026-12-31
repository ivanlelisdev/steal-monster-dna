local config = require(game.ReplicatedStorage.Shared.Config).trails
local v = Vector3.new
local hex = Color3.fromHex
local accents = { "72caff", "ddff56", "1746ff", "1864ff", "ffcf23", "fff598", "328616", "59eaff", "ff4cef", "c343ff" }
local rainbow = { "ff2244", "ff8713", "ffea00", "27ff69", "12dcff", "414bff", "da28ff" }
return function(root, id, height)
	local color, accent = config[id].color, hex(accents[id])
	local owned, strands, particles, bolts, history = {}, {}, {}, {}, {}
	local function attach()
		local a = Instance.new("Attachment", root)
		table.insert(owned, a)
		return a
	end
	local base = v(0, 0.78 - height, 0)
	local center = attach()
	center.Position = base
	local light = Instance.new("PointLight", center)
	light.Color = color
	light.Range = 8
	light.Brightness = 0
	light.Shadows = false
	-- Bridge the last simulation sample to the moving root, even between trail updates.
	local anchor = attach()
	anchor.Parent = workspace.Terrain
	local bridge = Instance.new("Beam", center)
	bridge.Attachment0, bridge.Attachment1 = center, anchor
	bridge.Enabled = false
	bridge.FaceCamera = true
	bridge.Width0, bridge.Width1 = 0.32, 1.15
	bridge.Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.55), color)
	bridge.LightEmission = 0.78
	bridge.LightInfluence = 0
	bridge.Transparency = NumberSequence.new(0.04, 0.6)
	local count = id == 8 and 7 or 3
	for i = 1, count do
		local a, b = attach(), attach()
		local t = Instance.new("Trail", a)
		t.Attachment0, t.Attachment1 = a, b
		t.FaceCamera = false
		t.MinLength = 0.04
		t.MaxLength = 19
		t.Lifetime = id == 8 and 0.84 or i == 1 and 0.73 or 0.54
		t.LightInfluence = 0
		t.LightEmission = id == 10 and 0.18 or 0.62
		t.Color = id == 8 and ColorSequence.new(hex(rainbow[i]))
			or ColorSequence.new(i == 1 and color or accent, i == 1 and accent or color)
		t.WidthScale = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.48),
			NumberSequenceKeypoint.new(0.16, 1),
			NumberSequenceKeypoint.new(1, 0),
		})
		t.Transparency = NumberSequence.new(id == 4 and 0.45 or 0.04, 1)
		t.Enabled = false
		strands[i] = { a = a, b = b, t = t }
	end
	local function emit(texture, c, d, size, rate, lift)
		local p = Instance.new("ParticleEmitter", center)
		p.Enabled = false
		p.Texture = "rbxasset://textures/particles/" .. texture .. ".dds"
		p.Color = ColorSequence.new(c, d)
		p.LightInfluence = 0
		p.LightEmission = texture == "sparkles_main" and 0.55 or (id == 9 and 0.48 or 0.97)
		p.Rate = rate
		p.Lifetime = NumberRange.new(0.34, 0.76)
		p.Speed = NumberRange.new(2, 5)
		p.SpreadAngle = Vector2.new(78, 78)
		p.Acceleration = v(0, lift, 0)
		p.Rotation = NumberRange.new(-180, 180)
		p.RotSpeed = NumberRange.new(-150, 150)
		p.Size = NumberSequence.new(size, 0)
		p.Transparency = NumberSequence.new(0.06, 1)
		table.insert(particles, p)
		return p
	end
	if id == 5 then
		emit("fire_main", hex("ffdf44"), hex("ff2300"), 3.1, 76, 8)
	elseif id >= 9 then
		emit("smoke_main", color, accent, 2.5, 42, 2)
	end
	if id == 7 then
		-- Large drops swell then fall, with smaller splashes above the ribbon.
		for i = 1, 2 do
			local drops =
				emit("sparkles_main", i == 1 and hex("65be00") or hex("e6ff52"), color, 1, i == 1 and 62 or 35, -35)
			drops.Texture = "rbxasset://textures/whiteCircle.png"
			drops.LightEmission = 0.12
			drops.Speed = NumberRange.new(i * 3, i * 5)
			drops.SpreadAngle = Vector2.new(85, 85)
			drops.Lifetime = NumberRange.new(0.28, 0.55)
			local r = i == 1 and 1.18 or 0.4
			drops.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, r * 0.6),
				NumberSequenceKeypoint.new(0.32, r),
				NumberSequenceKeypoint.new(1, 0),
			})
			drops.Transparency = NumberSequence.new(0.02, 0.28)
		end
	elseif id == 6 or id == 9 then
		local gold = id == 6
		local stars = emit(
			"sparkles_main",
			gold and hex("fff975") or hex("fffaff"),
			gold and hex("ff9900") or hex("ff42fa"),
			2,
			68,
			3
		)
		stars.LightEmission = 0.33
		stars.Speed = NumberRange.new(6, 11)
		stars.SpreadAngle = Vector2.new(130, 130)
		stars.Transparency = NumberSequence.new(0.02, 0.56)
		stars.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.35),
			NumberSequenceKeypoint.new(0.23, 2.3),
			NumberSequenceKeypoint.new(0.58, 0.65),
			NumberSequenceKeypoint.new(0.75, 1.4),
			NumberSequenceKeypoint.new(1, 0),
		})
		local dust = emit(
			"fire_sparks_main",
			gold and hex("ffb300") or hex("70eeff"),
			gold and hex("ffe445") or accent,
			1.5,
			54,
			-5
		)
		dust.Texture = "rbxasset://textures/whiteCircle.png"
		dust.Size = NumberSequence.new(0.22, 0)
		dust.SpreadAngle = Vector2.new(140, 140)
		dust.Speed = NumberRange.new(4, 10)
		dust.LightEmission = 0.65
	else
		emit("sparkles_main", id == 5 and accent or Color3.new(1, 1, 1), color, 1.1, id >= 4 and 52 or 21, 3)
	end
	-- Keep a small halo attached at the source as sparks drift away.
	emit("fire_main", color, accent, 2.8, 38, 0)
	local halo = particles[#particles]
	halo.LockedToPart = true
	halo.Speed = NumberRange.new(0.6)
	halo.Lifetime = NumberRange.new(0.12, 0.23)
	halo.Transparency = NumberSequence.new(0.58, 1)
	if id == 4 then
		for i = 1, 12 do
			local a, b = attach(), attach()
			a.Parent, b.Parent = workspace.Terrain, workspace.Terrain
			local pair = { a = a, b = b }
			for j = 1, 2 do
				local beam = Instance.new("Beam", a)
				beam.Enabled = false
				beam.Attachment0, beam.Attachment1 = a, b
				beam.FaceCamera = true
				beam.Segments = 1
				beam.Width0 = (j == 1 and 0.47 or 0.16) * (i > 8 and 0.55 or 1)
				beam.Width1 = beam.Width0 * 0.78
				beam.Color = ColorSequence.new(j == 1 and accent or color)
				beam.Transparency = NumberSequence.new(j == 1 and 0.3 or 0)
				beam.LightEmission = j == 1 and 0.35 or 0.8
				beam.LightInfluence = 0
				pair[j] = beam
			end
			bolts[i] = pair
		end
	end
	local last, moved, flash = nil, -1, -1
	local tier = script.Parent:GetAttribute("Graphics") or 3
	for _, emitter in particles do
		emitter.Rate *= if tier == 1 then .2 elseif tier == 2 then .55 else 1
	end
	local running = false
	local prevTime, speed = nil, 0
	local function step(pos, now)
		local distance = last and (last - pos).Magnitude or 0
		local dt = prevTime and now - prevTime or 0
		prevTime = now
		bridge.Enabled = distance > 0.015 and distance <= 18
		if bridge.Enabled then
			anchor.WorldPosition = center.WorldPosition + last - pos
			if dt > 0 then
				speed += (distance / dt - speed) * math.min(1, dt * 18)
			end
		end
		if distance > 18 then
			speed = 0
			for _, s in strands do
				s.t:Clear()
			end
			for _, p in particles do
				p:Clear()
			end
			moved = -1
			table.clear(history)
		elseif distance > 0.015 then
			moved = now
		end
		last = pos
		local active = now - moved < 0.075
		if active ~= running then
			running = active
			for _, p in particles do
				p.Enabled = active
			end
			for _, s in strands do
				s.t.Enabled = active
			end
			if not active then
				table.clear(history)
				for _, b in bolts do
					b[1].Enabled = false
					b[2].Enabled = false
				end
			end
		end
		light.Brightness = tier == 3 and active and 2.1 + 0.23 * math.sin(now * 18) or 0
		if not active then
			return
		end
		for i, s in strands do
			-- At sprint speed MaxLength cuts off the tail before it has time to fade.
			local lifetime = math.min(
				id == 8 and 0.84 or i == 1 and 0.73 or 0.54,
				(i == 1 or id == 8) and 18 / math.max(speed, 1) or 14 / math.max(speed, 1)
			)
			if math.abs(s.t.Lifetime - lifetime) > 0.006 then
				s.t.Lifetime = lifetime
			end
			local phase = now * (id == 5 and 23 or 10) + i * math.pi
			local side = i == 1 and 0 or math.sin(phase) * 0.87
			local y = i == 1 and 0 or 0.25 + math.cos(phase) * 0.6
			local width = i == 1 and 0.66 or 0.18
			if id == 7 then
				width = i == 1 and 0.76 + 0.31 * math.sin(now * 16) or 0.31
				side *= 0.67
				y *= 0.48
			elseif id == 8 then
				side = (i - 4) * 0.32
				y = 0.16 * math.sin(now * 9 + i * 0.4)
				width = 0.19
			end
			local mid = base + v(side, y, 0)
			s.a.Position = mid - v(width, 0, 0)
			s.b.Position = mid + v(width, 0, 0)
		end
		if id ~= 4 then
			return
		end
		local here = center.WorldPosition
		if not history[1] or (here - history[1]).Magnitude > 1.25 then
			table.insert(history, 1, here)
			history[10] = nil
		end
		bolts[1].a.WorldPosition = here
		if now - flash < 0.065 then
			return
		end
		flash = now
		local start = here
		for i, b in bolts do
			local target = history[i <= 8 and i + 1 or (i - 8) * 2]
			local visible = target ~= nil
			b[1].Enabled = visible
			b[2].Enabled = visible
			if visible then
				local scale = i <= 8 and 1 or 2
				if i > 8 then
					start = bolts[(i - 8) * 2 - 1].b.WorldPosition
				end
				b.a.WorldPosition = start
				start = target + v((math.random() - 0.5) * 2.3, math.random() * 1.25, 0) * scale
				b.b.WorldPosition = start
			end
		end
	end
	return {
		step = step,
		particles = particles,
		strands = strands,
		clear = function()
			for _, a in owned do
				a:Destroy()
			end
		end,
	}
end
