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
		end
		task.wait()
	end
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
