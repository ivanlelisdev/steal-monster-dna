-- Templates from Roblox model 134333975504750 share the same atlas across all zones.
local shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local library = shared:WaitForChild("Landscape")
local parts = library:WaitForChild("Parts")
local layout = require(shared:WaitForChild("Layout"))
local island = workspace:WaitForChild("Island")
-- Roblox imports this GLB facing the opposite direction around each mesh center.
local facing = CFrame.Angles(0, math.pi, 0)
local installed = {}
local retryAt = {}

-- The exported rosette batches share ten petals per plant. Two batches
-- have two petals per placement, the remaining six have one each.
local function decoration(index, batch, j)
	if index == 1 then
		if batch == 9 or batch == 10 or batch == 13 or batch == 16 then return j end
	else
		local first = if index == 3 then 6 else 10
		if batch >= first and batch < first+8 then
			return if batch < first+2 then math.ceil(j/2) else j
		end
	end
end

local function build(model, index)
	local templates = {}
	local batches = require(library:WaitForChild("Zone" .. index))
	for i, batch in batches do
		local name = string.format("Zone%d_%02d_%s", index, i - 1, batch[1][1])
		templates[i] = assert(parts:WaitForChild(name, 10), name)
	end
	local failed = false
	game:GetService("ContentProvider"):PreloadAsync(templates, function(_, status)
		if status ~= Enum.AssetFetchStatus.Success then
			failed = true
		end
	end)
	assert(not failed, "Biome assets unavailable")
	local details, lamps = {}, {}
	for i, batch in batches do
		local data, offset, instances = table.unpack(batch)
		local part = templates[i]:Clone()
		part.Parent = model
		local base = part.Size
		local origin = Vector3.new(table.unpack(offset))
		part.Material = if data[1] == "Glow" then Enum.Material.Neon else Enum.Material.SmoothPlastic
		part.CastShadow = data[1] ~= "Glow"

		part.CFrame = CFrame.new(origin) * facing
		for j, pose in instances do
			local p = if j == 1 then part else part:Clone()
			local scale = if pose[6] then Vector3.new(pose[5], pose[6], pose[7]) else pose[5]
			p.Size = base * scale
			p.CFrame = CFrame.new(pose[1], pose[2], pose[3])
				* CFrame.Angles(0, pose[4], 0)
				* CFrame.new(origin * scale)
				* facing
			p.Parent = model
			if index == 1 and data[1] == "Glow" then
				local lamp = Instance.new("PointLight")
				lamp.Color = Color3.fromRGB(255,175,69)
				lamp.Range, lamp.Brightness, lamp.Enabled = 21, 3.6, false
				lamp.Parent = p
				table.insert(lamps,lamp)
			end
			local group = decoration(index, i, j)
			if group then details[p] = (group*7 + index) % 10 end
		end
		task.wait()
	end
	local motes = {}
	local colors = {"FFCC65", "FFE1A0", "D4F8FF", "FF802C", "B6FF51"}
	for _,side in {-1,1} do
		local bank = Instance.new("Part")
		bank.Name = "Ambient"
		bank.Anchored, bank.CanCollide, bank.CanTouch, bank.CanQuery = true, false, false, false
		bank.Transparency = 1
		bank.Size = Vector3.new(12, 6, layout.span)
		bank.Position = Vector3.new(side*66, 6, -(index-.5)*layout.span)
		bank.Parent = model
		local dust = Instance.new("ParticleEmitter")
		dust.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		dust.Color = ColorSequence.new(Color3.fromHex(colors[index]))
		dust.Size = NumberSequence.new(.28)
		dust.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0,1), NumberSequenceKeypoint.new(.4,.28), NumberSequenceKeypoint.new(1,1)})
		dust.LightEmission = .65
		dust.Speed = NumberRange.new(.6, 2)
		dust.Lifetime = NumberRange.new(2, 4)
		dust.SpreadAngle = Vector2.new(30, 30)
		dust.EmissionDirection = if index <= 3 then Enum.NormalId.Bottom else Enum.NormalId.Top
		dust.Parent = bank
		table.insert(motes, dust)
	end
	local swarms = {}
	local function fireflies(pos, size)
		local field = Instance.new("Part")
		field.Name = "Fireflies"
		field.Anchored, field.CanCollide, field.CanTouch, field.CanQuery = true,false,false,false
		field.Transparency, field.Position, field.Size = 1,pos,size
		field.Parent = model
		local glow = Instance.new("ParticleEmitter")
		glow.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		glow.Color = ColorSequence.new(Color3.fromRGB(255,246,133),Color3.fromRGB(255,168,47))
		glow.LightEmission, glow.LightInfluence = 1,0
		glow.Speed, glow.Lifetime = NumberRange.new(.4,1.4), NumberRange.new(3,6)
		glow.SpreadAngle = Vector2.new(75,75)
		glow.Size = NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.24,.69,.18),
			NumberSequenceKeypoint.new(.48,.14),NumberSequenceKeypoint.new(.72,.56,.14),NumberSequenceKeypoint.new(1,0)})
		glow.Enabled = false
		glow.Parent = field
		table.insert(swarms,glow)
	end
	for _,side in {-1,1} do
		fireflies(Vector3.new(side*50,4,-(index-.5)*layout.span),Vector3.new(36,6,layout.span))
		if index == 1 then
			for _,z in {20,57,96,138} do
				fireflies(Vector3.new(side*78,3.5,z),Vector3.new(150,5,30))
			end
		end
	end
	local function nightLights()
		local night = script.Parent:GetAttribute("Night") == true
		local tier = script.Parent:GetAttribute("Environment") or 3
		for _,lamp in lamps do lamp.Enabled = night and tier > 1 end
		for _,glow in swarms do
			glow.Rate = if tier == 1 then 2 elseif tier == 2 then 7 else 14
			if night and not glow.Enabled then glow:Emit(glow.Rate*2) end
			glow.Enabled = night
			if not night then glow:Clear() end
		end
	end
	script.Parent:GetAttributeChangedSignal("Night"):Connect(nightLights)
	local function apply()
		nightLights()
		local tier = script.Parent:GetAttribute("Environment") or 3
		local threshold = if tier == 1 then 4 elseif tier == 2 then 7 else 10
		for _, dust in motes do
			dust.Rate = if tier == 1 then 1 elseif tier == 2 then 4 else 9
		end
		for p, rank in details do
			p.Parent = if rank < threshold then model else nil
		end
		for _, p in model:GetChildren() do
			p.CastShadow = p.Transparency == 0 and p.Material ~= Enum.Material.Neon and (tier == 3 or (tier == 2 and p.Size.Magnitude > 12))
		end
	end
	apply()
	script.Parent:GetAttributeChangedSignal("Environment"):Connect(apply)
end

local function swap(index)
	local model = Instance.new("Model")
	model.Name = "Landscape" .. index

	local ok, err = pcall(build, model, index)

	if not ok then
		model:Destroy()
		retryAt[index] = time() + 60
		warn("Landscape fallback", index, err)
		return
	end
	local zone = island:WaitForChild("Zone" .. index)
	model.Parent = island
	for _, p in zone:GetChildren() do
		if p.Name:sub(1, 5) == "Vista" then
			p.LocalTransparencyModifier = 1
			p.CastShadow = false
		end
	end
	installed[index] = true
end

-- The route has an open sightline through all five biomes. Build nearest first
-- and retain completed scenery so reversing direction never reveals a proxy.
local remaining = #layout.centers
while remaining > 0 do
	task.wait(0.4)
	local camera = workspace.CurrentCamera
	if not camera then
		continue
	end
	local depth = -camera.CFrame.Position.Z
	local nearest, distance = nil, math.huge
	for i in layout.centers do
		local delta = math.abs(depth - (i - 0.5) * layout.span)
		if not installed[i] and time() >= (retryAt[i] or 0) and delta < distance then
			nearest, distance = i, delta
		end
	end
	if nearest then
		swap(nearest)
		if installed[nearest] then
			remaining -= 1
		end
	end
end
