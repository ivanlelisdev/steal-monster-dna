-- Templates from Roblox model 134333975504750 share the same atlas across all zones.
local shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local library = shared:WaitForChild("Landscape")
local parts = library:WaitForChild("Parts")
local layout = require(shared:WaitForChild("Layout"))
local island = workspace:WaitForChild("Island")
-- Roblox imports this GLB facing the opposite direction around each mesh center.
local facing = CFrame.Angles(0, math.pi, 0)
local installed = {}
local resumeAt = 0
local function release(index)
	installed[index]()
	installed[index] = nil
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

	local function dispose()
		model:Destroy()
	end
	local ok, err = pcall(build, model, index)

	if not ok then
		dispose()
		resumeAt = time() + 60
		warn("Landscape fallback", index, err)
		return
	end
	local zone = island:WaitForChild("Zone" .. index)
	local function showBase(visible)
		for _, p in zone:GetChildren() do
			if p.Name:sub(1, 5) == "Vista" then
				p.LocalTransparencyModifier = if visible then 0 else 1
				p.CastShadow = visible
			end
		end
	end
	model.Parent = island
	showBase(false)
	installed[index] = function()
		showBase(true)
		dispose()
	end
end
while task.wait(0.4) do
	local camera = workspace.CurrentCamera
	if not camera then
		continue
	end
	local depth = math.max(0, -camera.CFrame.Position.Z)
	local current = math.clamp(math.floor(depth / layout.span) + 1, 1, #layout.centers)
	-- Keep the two nearest sections across a seam, with a dead band near
	-- the midpoint to prevent cycling meshes on small camera movements.
	local offset = depth - (current - 0.5) * layout.span
	local neighbor = current + math.sign(offset)
	for i in installed do
		if i ~= current and (math.abs(i - current) > 1 or (math.abs(offset) > 10 and i ~= neighbor)) then
			release(i)
		end
	end
	if time() >= resumeAt then
		if not installed[current] then
			swap(current)
		elseif depth > 0 and math.abs(offset) > 10 and layout.centers[neighbor] and not installed[neighbor] then
			swap(neighbor)
		end
	end
end
