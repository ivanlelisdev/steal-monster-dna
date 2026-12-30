-- The authoritative Island retains all physics and prompts. Only replace visuals
-- once a complete zone has been built. Keep native scenery on allocation failure.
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
local floorColors = { "83BD32", "F3BA62", "B6DCF5", "543442", "503958" }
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
	local originals = {}
	local function cover(group, market)
		for _, p in group:GetDescendants() do
			if not p:IsA("BasePart") then
				continue
			end
			local pos = p.Position
			local floor = p.CanCollide and p.Size.X >= layout.width and pos.Y < 0
			if market and not floor then
				-- Retain laboratory edges, station platforms and approach markers.
				if math.abs(pos.X) > 175 or (pos.Z > 6 and pos.Z < 29) or pos.Z > 49 then
					continue
				end
			end
			originals[p] = { p.LocalTransparencyModifier, p.CastShadow, p.Color }
			if floor then
				p.Color = Color3.fromHex(floorColors[index])
			else
				p.LocalTransparencyModifier = 1
				p.CastShadow = false
			end
		end
	end
	local zone = island:WaitForChild("Zone" .. index)
	cover(zone, false)
	if index == 1 then
		cover(island:WaitForChild("Market"), true)
	end
	model.Parent = island
	installed[index] = function()
		for p, state in originals do
			if p.Parent then
				p.LocalTransparencyModifier = state[1]
				p.CastShadow = state[2]
				p.Color = state[3]
			end
		end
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
