-- Blender geometry is local to each species. Keep the replicated rig for gameplay.
local assets = game:GetService("AssetService")
local encoding = game:GetService("EncodingService")
local http = game:GetService("HttpService")
local geometry = script.Parent:WaitForChild("Geometry")
local config = require(script.Parent.Config)
local looks = require(script.Parent.MutationLook)
local pending = {}
local cache = {}
local recent = {}
local building = false

local function decode(str)
	return encoding:Base64Decode(buffer.fromstring(str))
end

local atlasNames = { [5] = "Bramble", [20] = "Coal", [40] = "Thorn", [17] = "Tuskberg", [29] = "Rhino", [41] = "Tectonus", [22] = "Pyro", [26] = "Toxin", [4] = "Skybeak", [38] = "Skyfang", [14] = "Glacier", [31] = "Gorilla", [32] = "Colossus", [33] = "Frost", [34] = "Dragon", [35] = "Behemoth", [36] = "Venom", [37] = "Abyss" }
atlasNames[18] = "Icefang"
atlasNames[42] = "Frostbite"
atlasNames[24] = "BlazeRex"
atlasNames[43] = "Cryorex"
atlasNames[28] = "NeonBat"
atlasNames[44] = "Eclipse"
local function loadAtlas(name)
	local chunks = {}
	for _, source in geometry:GetChildren() do
		local index = source.Name:match("^" .. name .. "(%d+)$")
		if index then chunks[tonumber(index)] = source.Value end
	end
	local edge = if name == "Bramble" or name == "Coal" or name == "Thorn" or name == "Toxin" or name == "Pyro" or name == "Tuskberg" or name == "Rhino" or name == "Tectonus" then 512 else 1024
	local size = Vector2.new(edge, edge)
	local pixels = encoding:DecompressBuffer(decode(table.concat(chunks)), Enum.CompressionAlgorithm.Zstd)
	assert(buffer.len(pixels) == size.X * size.Y * 4)
	local image = assert(assets:CreateEditableImage({ Size = size }), "Image budget exhausted")
	image:WritePixelsBuffer(Vector2.zero, size, pixels)
	return Content.fromObject(image), http:JSONDecode(geometry[name .. "UV"].Value)
end

local partFrom = require(script.Parent.PackedMesh)

-- A cached template and every visible clone share the same editable assets.
-- Release them immediately after the last user, even during rapid index scrolling.
local function release(template)
	template.users -= 1
	if template.users > 0 then return end
	cache[template.id] = nil
	for _, part in template.model:GetChildren() do
		part.MeshContent.Object:Destroy()
	end
	if template.texture then template.texture.Object:Destroy() end
	template.model:Destroy()
end

local function trim(limit)
	while #recent > limit do
		local old = table.remove(recent, 1)
		release(cache[old])
	end
end

-- Give color-only exports a swatch atlas so skins can share the same mesh.
local function swatches()
	local image = assets:CreateEditableImage({Size = Vector2.new(256,256)})
	if not image then return end
	local pixels = buffer.create(256*256*4)
	local seen = {}
	local function index(c)
		local key = math.round(c.R*15)*256 + math.round(c.G*15)*16 + math.round(c.B*15)
		if not seen[key] then
			seen[key] = true
			local rgba = math.round(c.R*255)+math.round(c.G*255)*256+math.round(c.B*255)*65536+4278190080
			local start = math.floor(key/64)*1024 + key%64*4
			for row=0,3 do
				for x=0,3 do buffer.writeu32(pixels,(start+row*256+x)*4,rgba) end
			end
		end
		return key
	end
	return Content.fromObject(image), index, pixels
end

local function build(id)
	local source = assert(geometry:WaitForChild(tostring(id), 15), "Missing geometry")
	local payload = source.Value
	if payload:sub(1, 2) == "Z:" then
		payload = buffer.tostring(encoding:DecompressBuffer(decode(payload:sub(3)), Enum.CompressionAlgorithm.Zstd))
	end
	local parts = http:JSONDecode(payload)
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
	local palette, pixels
	if not texture then
		texture, palette, pixels = swatches()
	end
	local template = { id = id, model = model, texture = texture, users = 1, images = {} }
	for i, data in parts do
		local uv = uvs and decode(uvs[i])
		if data[8] then template.mouth = decode(data[8]) end
		local ok, part = pcall(partFrom, data, texture, uv, palette)
		if not ok then
			release(template)
			error(part)
		end
		part.Parent = model
	end
	if pixels then texture.Object:WritePixelsBuffer(Vector2.zero, texture.Object.Size, pixels) end
	model.Name = "Sculpt"
	model.WorldPivot = CFrame.identity
	return template
end

local function apply(model, template)
	if not model:IsDescendantOf(game) or not model.PrimaryPart then
		model:SetAttribute("RequestedSculpt", nil)
		return
	end
	local skin = template.model:Clone()
	template.users += 1
	skin.Destroying:Once(function() release(template) end)
	if template.mouth then
		local ok, err = pcall(require(script.Parent.GorillaJaw).bind, skin.Mouth, template.mouth)
		if not ok or not model:IsDescendantOf(game) or not model.PrimaryPart then
			if not ok then warn("Gorilla mouth unavailable", err) end
			skin:Destroy()
			model:SetAttribute("RequestedSculpt", nil)
			model:SetAttribute("RetrySculptAt", os.clock() + 2)
			return
		end
	end
	local mutation = model:GetAttribute("Mutation") or 1
	local variant = config.mutations[mutation]
	local paint = looks.palette(variant)
	if paint and template.texture then
		local entry = template.images[mutation]
		if not entry then
			local source = template.texture.Object
			local size = math.min(source.Size.X,512)
			local image = assets:CreateEditableImage({Size = Vector2.new(size,size)})
			if not image and size > 256 then
				size = 256
				image = assets:CreateEditableImage({Size = Vector2.new(size,size)})
			end
			if image then
				local pixels = source:ReadPixelsBuffer(Vector2.zero, source.Size)
				image:WritePixelsBuffer(Vector2.zero, image.Size, looks.pixels(pixels, source.Size.X, size, paint))
				entry = {image = image, users = 0}
				template.images[mutation] = entry
			end
		end
		if entry then
			entry.users += 1
			skin.Destroying:Once(function()
				entry.users -= 1
				if entry.users == 0 then
					template.images[mutation] = nil
					entry.image:Destroy()
				end
			end)
			for _, part in skin:GetChildren() do part.TextureContent = Content.fromObject(entry.image) end
		else
			for _, part in skin:GetChildren() do
				part.TextureContent = Content.none
				part.Color = variant.color
			end
		end
	elseif paint then
		for _, part in skin:GetChildren() do part.Color = variant.color end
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
	if paint then looks.finish(skin, variant) end
	if mutation ~= 1 then skin:SetAttribute("Finish", mutation) end
	-- Server removal can detach the replicated parent without destroying client-only children.
	skin.AncestryChanged:Connect(function()
		if skin.Parent and not skin:IsDescendantOf(game) then
			skin:Destroy()
			model:SetAttribute("RequestedSculpt", nil)
		end
	end)
end

-- A request with only a species ID warms the cache during extraction.
return function(model, id)
	if model and (model:GetAttribute("RequestedSculpt") or os.clock() < (model:GetAttribute("RetrySculptAt") or 0)) then
		return
	end
	id = if model then model:GetAttribute("DNA") else id
	if not id or not config.creatures[id] or (model and not model.PrimaryPart) then
		return
	end
	if model then model:SetAttribute("RequestedSculpt", true) end
	if cache[id] then
		if model then task.spawn(apply, model, cache[id]) end
	elseif pending[id] then
		if model then table.insert(pending[id], model) end
	else
		pending[id] = { model }
		task.defer(function()
			while building do
				task.wait()
			end
			building = true
			-- Keep live templates, but free unused mesh and image budgets before conversion.
			trim(0)
			local ok, template = pcall(build, id)
			if not ok and tostring(template):lower():find("memory") then
				-- Decorative meshes yield to an active creature before the retry.
				local island = workspace:FindFirstChild("Island")
				if island then island:SetAttribute("MeshPressure", time()) end
				trim(0)
				task.wait()
				ok, template = pcall(build, id)
			end
			building = false
			local waiting = pending[id]
			pending[id] = nil
			if not ok then
				warn("Sculpt unavailable", id, template)
				for _, target in waiting do
					target:SetAttribute("RetrySculptAt", os.clock() + 2)
					target:SetAttribute("RequestedSculpt", nil)
				end
				return
			end
			cache[id] = template
			table.insert(recent, id)
			for _, target in waiting do
				task.spawn(apply, target, template)
			end
		end)
	end
end
