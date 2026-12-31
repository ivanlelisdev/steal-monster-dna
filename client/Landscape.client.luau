-- The island ships with the new low-detail landscape and gameplay collision.
-- Stream detailed meshes over that baseline without ever loading the retired map.
local shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local packed = require(shared:WaitForChild("PackedMesh"))
local library = shared:WaitForChild("Landscape")
local layout = require(shared:WaitForChild("Layout"))
local island = workspace:WaitForChild("Island")
local installed = {}
local resumeAt = 0
local function release(index)
	installed[index]()
	installed[index] = nil
end
island:GetAttributeChangedSignal("MeshPressure"):Connect(function()
	resumeAt = time() + 60
	for i in installed do
		release(i)
	end
end)

local function build(model, index, sources)
	for _, batch in require(library:WaitForChild("Zone" .. index)) do
		if time() < resumeAt then
			return
		end
		local data, offset, instances = table.unpack(batch)
		local part = packed(data)
		table.insert(sources, part.MeshContent.Object)
		part.Parent = model
		local base = part.Size * 32
		local origin = Vector3.new(table.unpack(offset)) + part.Position * 32
		part.DoubleSided = true
		part.Material = if data[1] == "Glow" then Enum.Material.Neon else Enum.Material.SmoothPlastic
		part.CastShadow = data[1] ~= "Glow"
		part.Size = base
		part.CFrame = CFrame.new(origin)
		for j, pose in instances do
			local p = if j == 1 then part else part:Clone()
			local scale = if pose[6] then Vector3.new(pose[5], pose[6], pose[7]) else pose[5]
			p.Size = base * scale
			p.CFrame = CFrame.new(pose[1], pose[2], pose[3]) * CFrame.Angles(0, pose[4], 0) * CFrame.new(origin * scale)
			p.Parent = model
		end
		task.wait()
	end
end

local function swap(index)
	local model = Instance.new("Model")
	model.Name = "Landscape" .. index
	local sources = {}
	local function dispose()
		model:Destroy()
		for _, mesh in sources do
			mesh:Destroy()
		end
	end
	local ok, err = pcall(build, model, index, sources)
	if time() < resumeAt then
		dispose()
		return
	end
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
