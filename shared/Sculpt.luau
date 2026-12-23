-- Blender geometry is local to each species. Keep the replicated rig for gameplay.
local assets = game:GetService("AssetService")
local encoding = game:GetService("EncodingService")
local http = game:GetService("HttpService")
local geometry = script.Parent:WaitForChild("Geometry")
local config = require(script.Parent.Config)
local pending = {}
local cache = {}
local recent = {}
local unavailable = false
local building = false

local function decode(str)
	return encoding:Base64Decode(buffer.fromstring(str))
end

local function partFrom(data)
	local edit = assert(assets:CreateEditableMesh(), "Mesh memory exhausted")
	local coords, triangles = decode(data[4]), decode(data[5])
	local vertices, colors = {}, {}
	for i = 0, buffer.len(coords) - 1, 6 do
		local v = Vector3.new(buffer.readi16(coords, i), buffer.readi16(coords, i + 2), buffer.readi16(coords, i + 4))
		vertices[i / 6] = edit:AddVertex(v / 4096)
	end
	for i, hex in data[3] do
		colors[i - 1] = edit:AddColor(Color3.fromHex(hex), 1)
	end
	local normals = data[6] and decode(data[6])
	local ids = {}
	local function normal(i)
		local v = Vector3.new(buffer.readi8(normals, i), buffer.readi8(normals, i + 1), buffer.readi8(normals, i + 2))
		if not ids[v] then
			ids[v] = edit:AddNormal(v.Unit)
		end
		return ids[v]
	end
	for i = 0, buffer.len(triangles) - 1, 7 do
		local a, b, c = buffer.readu16(triangles, i), buffer.readu16(triangles, i + 2), buffer.readu16(triangles, i + 4)
		local face = edit:AddTriangle(vertices[a], vertices[b], vertices[c])
		local color = colors[buffer.readu8(triangles, i + 6)]
		edit:SetFaceColors(face, { color, color, color })
		if normals then
			local j = i / 7 * 9
			edit:SetFaceNormals(face, { normal(j), normal(j + 3), normal(j + 6) })
		end
	end
	-- EditableMesh keeps the source origin. Center vertices once so bounds and pivots agree.
	local center = edit:GetCenter()
	for _, vertex in vertices do
		edit:SetPosition(vertex, edit:GetPosition(vertex) - center)
	end
	local fixed = assets:CreateEditableMeshAsync(Content.fromObject(edit), { FixedSize = true })
	edit:Destroy()
	assert(fixed, "Mesh memory exhausted")
	local part = assets:CreateMeshPartAsync(Content.fromObject(fixed))
	local pivot = Vector3.new(table.unpack(data[2]))

	part.Name = data[1]
	if normals then
		part.Material = Enum.Material.SmoothPlastic
	end
	part.CFrame = CFrame.new(center)
	part.PivotOffset = CFrame.new(pivot - center)
	part:SetAttribute("Rest", CFrame.new(pivot))
	part.Color = Color3.new(1, 1, 1)
	part.Anchored = true
	part.CanTouch, part.CanQuery, part.CanCollide = false, false, false
	return part
end

local function build(id)
	local source = assert(geometry:WaitForChild(tostring(id), 15), "Missing geometry")
	local parts = http:JSONDecode(source.Value)
	local model = Instance.new("Model")
	for _, data in parts do
		partFrom(data).Parent = model
	end
	model.Name = "Sculpt"
	model.WorldPivot = CFrame.identity
	return model
end

local function apply(model, template)
	if not model.Parent or not model.PrimaryPart then
		return
	end
	local skin = template:Clone()
	local mutation = model:GetAttribute("Mutation") or 1
	if mutation > 1 then
		for _, part in skin:GetChildren() do
			local tint = config.mutations[mutation].color
			if mutation == 7 then
				tint = Color3.fromHSV((part.Position.Y * 0.22) % 1, 0.8, 1)
			end
			part.Color = part.Color:Lerp(tint, 0.61)
		end
	end
	skin:ScaleTo(model:GetScale())
	skin:PivotTo(model:GetPivot())
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.LocalTransparencyModifier = 1
		end
	end
	skin.Parent = model
end

return function(model)
	if unavailable or model:GetAttribute("RequestedSculpt") then
		return
	end
	local id = model:GetAttribute("DNA")
	if not id or id > 40 or not model.PrimaryPart then
		return
	end
	model:SetAttribute("RequestedSculpt", true)
	if cache[id] then
		apply(model, cache[id])
	elseif pending[id] then
		table.insert(pending[id], model)
	else
		pending[id] = { model }
		task.defer(function()
			while building do
				task.wait()
			end
			building = true
			local ok, template = pcall(build, id)
			building = false
			local waiting = pending[id]
			pending[id] = nil
			if not ok then
				if not unavailable then
					warn("Using standard mutant models", template)
				end
				unavailable = not tostring(template):find("memory")
				return
			end
			cache[id] = template
			table.insert(recent, id)
			if #recent > 3 then
				local old = table.remove(recent, 1)
				cache[old]:Destroy()
				cache[old] = nil
			end
			for _, target in waiting do
				apply(target, template)
			end
		end)
	end
end
