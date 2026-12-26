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

local atlasNames = { [34] = "Dragon", [35] = "Behemoth" }
local function loadAtlas(name)
	local chunks = {}
	for _, source in geometry:GetChildren() do
		local index = source.Name:match("^" .. name .. "(%d+)$")
		if index then chunks[tonumber(index)] = source.Value end
	end
	local size = Vector2.new(1024, 1024)
	local pixels = encoding:DecompressBuffer(decode(table.concat(chunks)), Enum.CompressionAlgorithm.Zstd)
	assert(buffer.len(pixels) == size.X * size.Y * 4)
	local image = assert(assets:CreateEditableImage({ Size = size }), "Image budget exhausted")
	image:WritePixelsBuffer(Vector2.zero, size, pixels)
	return Content.fromObject(image), http:JSONDecode(geometry[name .. "UV"].Value)
end

local partFrom = require(script.Parent.PackedMesh)

local function build(id)
	local source = assert(geometry:WaitForChild(tostring(id), 15), "Missing geometry")
	local parts = http:JSONDecode(source.Value)
	local model = Instance.new("Model")
	local texture, uvs
	if atlasNames[id] then
		local ok, atlas, coordinates = pcall(loadAtlas, atlasNames[id])
		if ok then
			texture, uvs = atlas, coordinates
		else
			warn(atlasNames[id] .. " texture unavailable, using baked vertex colors", atlas)
		end
	end
	for i, data in parts do
		partFrom(data, texture, uvs and decode(uvs[i])).Parent = model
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
	if model:GetAttribute("DNA") == 34 and model:GetAttribute("Zone") == 4 then
		-- Keep the baked membranes luminous in the volcano's shadow.
		for _, part in { skin.WingLeft, skin.WingRight, skin.Body } do
			local attachment = Instance.new("Attachment")
			attachment.Position = Vector3.new(0, 0, -9)
			attachment.Parent = part
			local light = Instance.new("PointLight")
			light.Shadows = false
			light.Range = 24
			light.Color = Color3.fromRGB(255, 220, 180)
			light.Brightness = if part == skin.Body then 1.45 else 2.15
			light.Parent = attachment
		end
	end
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.LocalTransparencyModifier = 1
		end
	end
	skin.Parent = model
end

-- A request with only a species ID warms the cache during extraction.
return function(model, id)
	if unavailable or (model and model:GetAttribute("RequestedSculpt")) then
		return
	end
	id = if model then model:GetAttribute("DNA") else id
	if not id or id > 40 or (model and not model.PrimaryPart) then
		return
	end
	if model then model:SetAttribute("RequestedSculpt", true) end
	if cache[id] then
		if model then apply(model, cache[id]) end
	elseif pending[id] then
		if model then table.insert(pending[id], model) end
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
				unavailable = not atlasNames[id] and not tostring(template):find("memory")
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
