-- Lab pets use local arcs, so a turn or teleport never drags a ribbon across the pen.
local variants = require(script.Parent.Config).mutations
local active = {}
local white = Color3.new(1,1,1)
local rainbow = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromHex("FF518E")),
	ColorSequenceKeypoint.new(.25, Color3.fromHex("FFDF45")),
	ColorSequenceKeypoint.new(.5, Color3.fromHex("42FFB5")),
	ColorSequenceKeypoint.new(.75, Color3.fromHex("38BCFF")),
	ColorSequenceKeypoint.new(1, Color3.fromHex("EF61FF")),
})

local function make(skin, variant)
	local name, color = variant.name, variant.color
	local ice = name == "Frozen" or name == "Lunar" or name == "Crystal"
	local fire = name == "Magma" or name == "Solar" or name == "Spiritfire" or name == "Supernova"
	local poison = name == "Toxic" or name == "Mossy" or name == "Jade"
	local dark = name == "Void" or name == "Dark Matter" or name == "Eclipse" or name == "Abyssal"
	local prism = name == "Rainbow" or name == "Prismatic" or name == "Aurora"
	local cosmic = variant.tier == "Cosmic" or variant.tier == "Astral" or name == "Galaxy"
	local electric = name == "Storm" or name == "Glitched"
	local body = skin:FindFirstChild("Body") or skin:FindFirstChild("Torso") or skin:GetChildren()[1]
	local radius = math.clamp(skin:GetExtentsSize().Magnitude*.21,.75,4)
	local highlight = if dark then Color3.fromHex("B147FF") elseif fire then Color3.fromHex("FFDD56")
		elseif cosmic then Color3.fromHex("80F6FF") else color:Lerp(white,.74)
	local effects = {}
	local function particles(texture,rate,size,lift,opacity)
		local p = Instance.new("ParticleEmitter")
		p.Name = "MutationFX"
		p.Texture = if texture == "drop" then "rbxasset://textures/whiteCircle.png"
			else "rbxasset://textures/particles/"..texture..".dds"
		p.Color = if prism then rainbow else ColorSequence.new(highlight,color)
		p.Transparency = NumberSequence.new(1-opacity,1)
		p.LightEmission = if dark or poison then .35 else .85
		p.LightInfluence = 0
		p.ZOffset = radius*.33
		p.SpreadAngle = Vector2.new(72,72)
		p.Lifetime = NumberRange.new(.45,1)
		p.Rate = rate
		p.Rotation = NumberRange.new(0,360)
		p.RotSpeed = NumberRange.new(-80,80)
		p.Speed = NumberRange.new(radius*.72,radius*1.62)
		p.Acceleration = Vector3.new(0,lift*radius,0)
		p.EmissionDirection = if lift < 0 then Enum.NormalId.Bottom else Enum.NormalId.Top
		p.Size = NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.22,size*radius),NumberSequenceKeypoint.new(1,0)})
		p.Parent = body
		table.insert(effects,p)
	end
	if name == "Big" then
		particles("smoke_main",5,.75,-1.9,.22)
		particles("drop",6,.072,-2.2,.84)
	elseif name == "Mini" then
		particles("sparkles_main",7,.41,1.8,.9)
	elseif fire then
		particles("fire_main",19,1.03,2,.91)
		particles("drop",18,.083,3.6,1)
	elseif ice or dark or poison or name == "Phantom" then
		particles("smoke_main",10,1.36,if ice then -1.1 else .8,.46)
		particles(if poison then "drop" else "sparkles_main",16,if poison then .15 else .52,if ice then -2 else 1.8,.96)
	else
		particles("sparkles_main",if cosmic then 16 else 8,.49,.42,1)
		particles("drop",10,.062,1.15,.98)
	end

	local arcs = {}
	local function arc(tilt, direction)
		local a,b = Instance.new("Attachment"),Instance.new("Attachment")
		a.Parent,b.Parent = body,body
		local beam = Instance.new("Beam")
		beam.Name = "MutationArc"
		beam.Attachment0,beam.Attachment1 = a,b
		beam.FaceCamera = true
		beam.LightEmission = if dark then .42 else .86
		beam.LightInfluence = 0
		beam.Segments = 16
		beam.Color = if prism then rainbow else ColorSequence.new(highlight,color)
		beam.Transparency = NumberSequence.new(.04,1)
		beam.Width0,beam.Width1 = radius*(if prism then .16 else .079),0
		beam.CurveSize0 = -radius*.93
		beam.CurveSize1 = -radius*.93
		beam.Parent = a
		local star = Instance.new("ParticleEmitter")
		star.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		star.Color = ColorSequence.new(highlight,color)
		star.Size = NumberSequence.new(.42*radius,0)
		star.LightEmission = 1
		star.Rate = 15
		star.Speed = NumberRange.new(0)
		star.Lifetime = NumberRange.new(.21)
		star.LockedToPart = true
		star.Parent = a
		table.insert(effects,beam)
		table.insert(effects,star)
		table.insert(arcs,{a,b,CFrame.Angles(tilt,0,tilt*.52),direction})
	end
	if cosmic or dark then
		arc(.59,1)
		arc(-.49,-.73)
	elseif prism or electric or name == "Golden" or variant.tier == "Divine" or variant.tier == "Celestial" then
		arc(.31,1)
	end
	local bolts = {}
	if electric then
		local previous
		for i=1,6 do
			local a = Instance.new("Attachment",body)
			if previous then
				local bolt = Instance.new("Beam",a)
				bolt.Attachment0,bolt.Attachment1 = previous,a
				bolt.FaceCamera = true
				bolt.Color = ColorSequence.new(highlight,color)
				bolt.LightEmission = 1
				bolt.Width0,bolt.Width1 = radius*.055,radius*.038
				bolt.Enabled = false
				table.insert(effects,bolt)
			end
			bolts[i] = a
			previous = a
		end
	end
	local light
	if fire or electric or name == "Golden" or ice then
		light = Instance.new("PointLight")
		light.Color = color
		light.Range = radius*2.2
		light.Shadows = false
		light.Parent = body
		table.insert(effects,light)
	end
	-- Near-field accents are attached to the current rig, outside its pose and bounds.
	local accents, feathers, shards = {}, {}, {}
	local function accent(obj)
		table.insert(accents,obj)
		return obj
	end
	local function beam(a,b,from,to)
		local strip = accent(Instance.new("Beam"))
		strip.Name = "MutationEdge"
		strip.Attachment0,strip.Attachment1 = a,b
		strip.FaceCamera = true
		strip.Color = ColorSequence.new(from,to)
		strip.LightEmission = if dark then .28 else .68
		strip.LightInfluence = 0
		strip.Segments = 1
		strip.Width0,strip.Width1 = 0,0
		strip.Parent = a
		return strip
	end
	local function detail()
		for _,sign in {-1,1} do
			local wing = skin:FindFirstChild(if sign == -1 then "WingLeft" else "WingRight")
			local anchor = wing or body
			local side = if wing then math.sign(wing:GetAttribute("Rest").Position.X) else sign
			local outer
			for j=1,if wing then 3 else 2 do
				local root = Instance.new("Attachment",anchor)
				local tip = Instance.new("Attachment",anchor)
				root.Position = if wing then Vector3.new(side*anchor.Size.X*(.53-.102*j),anchor.Size.Y*(.36-.23*j),.14)
					else Vector3.new(side*anchor.Size.X*.39,anchor.Size.Y*(.49-.23*j),anchor.Size.Z*.21)
				root.Axis = Vector3.new(side,.08,.5).Unit
				tip.Axis = Vector3.new(side,.76,.3).Unit
				local ribbon = beam(root,tip,highlight,color)
				ribbon.Segments = 8
				if prism then ribbon.Color = rainbow end
				ribbon.Transparency = NumberSequence.new(.08,.86)
				ribbon.CurveSize0,ribbon.CurveSize1 = radius*.22,radius*.15
				table.insert(feathers,{root,tip,ribbon,side,j,wing ~= nil})
				if j == 1 then outer = root end
				if wing and j == 2 then
					local streak = accent(Instance.new("Trail"))
					streak.Attachment0,streak.Attachment1 = outer,root
					streak.FaceCamera = true
					streak.Color = ribbon.Color
					streak.Transparency = NumberSequence.new(.21,1)
					streak.WidthScale = NumberSequence.new(.84,0)
					streak.LightEmission = .88
					streak.Lifetime = .28
					streak.MaxLength = radius*1.3
					streak.Parent = root
				end
				if j == 1 then
					local sparks = accent(Instance.new("ParticleEmitter"))
					sparks.Texture = if fire then "rbxasset://textures/particles/fire_main.dds" else "rbxasset://textures/particles/sparkles_main.dds"
					sparks.Color = ribbon.Color
					sparks.Rate = if fire then 13 else 8
					sparks.Lifetime = NumberRange.new(.27,.54)
					sparks.LightEmission = .88
					sparks.Speed = NumberRange.new(.4,.85)
					sparks.Size = NumberSequence.new(radius*(if fire then .41 else .25),0)
					sparks.Parent = tip
				end
			end
		end
		local base = if fire or dark then Color3.fromHex("221730") else color:Lerp(Color3.new(),.42)
		for i=1,if ice then 9 elseif variant.tier == "Common" then 4 else 7 do
			local top,mid,bottom = Instance.new("Attachment",body),Instance.new("Attachment",body),Instance.new("Attachment",body)
			local upper = beam(mid,top,color,highlight)
			local lower = beam(mid,bottom,base,color)
			if fire then
				upper.Color = ColorSequence.new(color,base)
				upper.LightEmission,lower.LightEmission = .24,.14
			end
			table.insert(shards,{top,mid,bottom,upper,lower})
		end
	end
	local detailed, last, pulse = false, -math.huge, -1
	local previousTier
	local function amplify(t,near,tier)
		if near ~= detailed or tier ~= previousTier then
			if near and #accents == 0 then detail() end
			detailed = near
			for _,item in accents do
				item.Enabled = near and (tier == 3 or item:IsA("Trail"))
				if item:IsA("Trail") then item.Lifetime = if tier == 3 then .28 else .13 end
				if not near and (item:IsA("ParticleEmitter") or item:IsA("Trail")) then item:Clear() end
			end
			last = -math.huge
		end
		if not near or t-last < 1/40 then return end
		last = t
		local cycle = t%3.04
		if tier == 3 and cycle < pulse then
			for _,item in accents do
				if item:IsA("ParticleEmitter") then item:Emit(7) end
			end
		end
		pulse = cycle
		local hit = math.exp(-cycle*3.4)
		for _,f in feathers do
			local root,tip,ribbon,sign,j,wing = table.unpack(f)
			local beat = math.sin(t*6.2-.72*j)
			local extent = radius*(.52+.14*beat+.26*hit)
			tip.Position = root.Position + Vector3.new(sign*(if wing then 1.12-.14*j else .61),.81-.33*j,if wing then .79 else 1.13)*extent
			ribbon.Width0 = radius*(.087+.055*hit+.024*beat)
		end
		if tier < 3 then return end
		for i,s in shards do
			local top,mid,bottom,upper,lower = table.unpack(s)
			local u = (t*(if fire then .42 elseif dark then .23 else .32)+i*.618)%1
			local angle = i*2.4+t*(if electric then 1.4 else .72)
			local side = math.cos(angle)
			local spread = (if ice then 1.36+.34*hit elseif fire then 1.58 else 1.45)
			local y = (if dark or name == "Big" then 1-u else u)*2.12-.98
			local pos = Vector3.new(spread*side,y+.24*hit,.65+.78*math.sin(angle))*radius
			local size = radius*math.min(1,math.sin(u*math.pi)*2.7)
			local axis = Vector3.new(side*.39,1,0).Unit*size
			mid.Position = pos
			top.Position = pos+axis*(if ice then .45 else .18)
			bottom.Position = pos-axis*.13
			local width = size*(if fire or name == "Big" then .235 else .148)
			upper.Width0,lower.Width0 = width,width
			if fire or electric or name == "Big" then upper.Width1,lower.Width1 = width*.77,width*.82 end
		end
	end
	local enabled = true
	local rates = {}
	for _,item in effects do
		if item:IsA("ParticleEmitter") then rates[item] = item.Rate end
	end
	return function(t, visible, close, tier)
		amplify(t,visible and close ~= false and tier > 1,tier)
		if enabled ~= visible or previousTier ~= tier then
			previousTier = tier
			enabled = visible
			for i,item in effects do
				item.Enabled = visible and (tier == 3 or (tier == 2 and item ~= light) or i == 1)
				if rates[item] then
					item.Rate = rates[item] * (if tier == 1 then .25 elseif tier == 2 then .6 else 1)
					if not item.Enabled then item:Clear() end
				end
			end
		end
		if not visible then return end
		local flash = tier > 1 and electric and math.sin(t*14+math.sin(t*7))>.91
		if electric then
			local tick = math.floor(t*14)
			for i,a in bolts do
				local beam = a:FindFirstChildOfClass("Beam")
				if beam then beam.Enabled = flash end
				if flash then
					a.Position = Vector3.new((i-3.5)*.51, .54+.31*math.sin(tick+i*9),math.cos(tick)*.83)*radius
				end
			end
		end
		if light then light.Brightness = if flash then 1.2 else .38+.2*math.sin(t*(if fire then 7 else 3)) end
		for _,ring in arcs do
			local angle = t*ring[4]*(if electric then 4 else 2.1)
			local orbit = CFrame.new(0,radius*(.12*math.sin(t*2)-.09),0)*ring[3]*CFrame.Angles(0,angle,0)
			ring[1].CFrame = orbit*CFrame.new(0,0,radius*1.18)
			ring[2].CFrame = orbit*CFrame.Angles(0,-2.1,0)*CFrame.new(0,0,radius*1.18)
		end
		if name == "Rainbow" or name == "Glitched" then
			for _,part in skin:GetChildren() do
				part.Color = if name == "Rainbow" then Color3.fromHSV((t*.24+part:GetAttribute("Rest").Y*.18)%1,.56,1)
					elseif flash then Color3.fromRGB(255,84,180) else white
			end
		end
	end
end

return function(skin, mutation, time, visible, close, tier)
	local update = active[skin]
	if not update and visible then
		update = make(skin,variants[mutation])
		active[skin] = update
		skin.Destroying:Once(function() active[skin] = nil end)
	end
	if update then update(time,visible,close,tier or 3) end
end
