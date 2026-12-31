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
local library = script.Parent:WaitForChild("Static")
task.spawn(function()
	local items = {}
	for _, key in {"Pet1","Pet3","Pet4"} do
		for _, part in library:WaitForChild(key):GetChildren() do table.insert(items,part) end
	end
	game:GetService("ContentProvider"):PreloadAsync(items)
end)
local function pixelsFor(id)
	local name = atlasNames[id]
	if not name then
		local pixels = buffer.create(512*512*4)
		for k=0,4095 do
			local color = math.floor(k/256)*17 + math.floor(k/16)%16*4352 + k%16*1114112 + 4278190080
			local offset = (math.floor(k/64)*512+k%64)*8
			for y=0,7 do
				for x=0,7 do buffer.writeu32(pixels,(offset+y*512+x)*4,color) end
			end
		end
		return pixels,512
	end
	local raw = geometry:WaitForChild(name.."1").Value
	if name ~= "NeonBat" and name ~= "Eclipse" then raw ..= geometry:WaitForChild(name.."2").Value end
	local pixels = encoding:DecompressBuffer(decode(raw),Enum.CompressionAlgorithm.Zstd)
	return pixels,math.sqrt(buffer.len(pixels)/4)
end

local partFrom = require(script.Parent.PackedMesh)

-- Rigid parts share uploaded IDs. Only the two morphing jaws own mesh objects.
-- Release them immediately after the last user, even during rapid index scrolling.
local function release(template)
	template.users -= 1
	if template.users > 0 then return end
	cache[template.id] = nil
	for _, part in template.model:GetChildren() do
		if part.MeshContent.Object then part.MeshContent.Object:Destroy() end
	end
	template.model:Destroy()
end

local function trim(limit)
	while #recent > limit do
		local old = table.remove(recent, 1)
		release(cache[old])
	end
end

local function build(id)
	local model = Instance.new("Model")
	model.Name = "Sculpt"
	local folder = assert(library:WaitForChild("Pet"..id,10),"Missing static creature "..id)
	local template = {id=id, model=model, users=1, images={}}
	for _, part in folder:GetChildren() do part:Clone().Parent = model end
	assert(#model:GetChildren() == folder:GetAttribute("PartCount"), "Incomplete species "..id)
	-- Only the two morphing mouths require original vertex order.
	if id == 31 or id == 36 then
		local parts = http:JSONDecode(geometry:WaitForChild(tostring(id)).Value)
		local uvs = http:JSONDecode(geometry:WaitForChild(atlasNames[id].."UV").Value)
		for i,data in parts do
			if data[8] then
				template.mouth = decode(data[8])
				local mouth = partFrom(data,Content.fromUri(library:GetAttribute(atlasNames[id])),decode(uvs[i]))
				mouth.Parent = model
			end
		end
	end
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
	if paint then
		local entry = template.images[mutation]
		if not entry then
			local ok, pixels, edge = pcall(pixelsFor,template.id)
			local size = 512
			local image = ok and assets:CreateEditableImage({Size = Vector2.new(size,size)})
			if ok and not image and size > 256 then
				size = 256
				image = assets:CreateEditableImage({Size = Vector2.new(size,size)})
			end
			if image then
				image:WritePixelsBuffer(Vector2.zero, image.Size, looks.pixels(pixels, edge, size, paint))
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
