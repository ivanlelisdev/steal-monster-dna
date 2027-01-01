-- Build only from reviewed Studio MeshPart ids and original imported dimensions.
local rb = require("@lune/roblox")
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local root = "assets/BaseEvolution/Roblox/"
local registry = serde.decode("json", fs.readFile(root .. "uploads.json"))
assert(registry.owner == 2638224483)
local folder = rb.Instance.new("Folder")
folder.Name = "BaseV04"
local function id(value)
	assert(type(value) == "string" and value:match("^[1-9]%d+$"))
	return "rbxassetid://" .. value
end
for n = 1, 12 do
	local name = string.format("L%02d", n)
	local file = root .. "exports/" .. name
	local info = serde.decode("json", fs.readFile(file .. ".json"))
	local record = assert(registry[name])
	assert(record.sha256 == info.sha256 and serde.hash("sha256", fs.readFile(file .. ".glb")) == info.sha256)
	local level = rb.Instance.new("Folder")
	level.Name = name
	level.Parent = folder
	for key, part in info.parts do
		local ref = assert(record.parts[key], key)
		local module, mode = key:match("^L%d+_(%a+)_(%a+)_")
		local mesh = rb.Instance.new("MeshPart")
		mesh.Name = key
		mesh.MeshId = id(ref.mesh)
		mesh.TextureID = id(record.texture)
		mesh.InitialSize = rb.Vector3.new(table.unpack(ref.initialSize))
		local x, y, z = table.unpack(part.size)
		mesh.Size = rb.Vector3.new(x, z, y)
		assert((mesh.InitialSize - mesh.Size * 0.28).Magnitude < 0.01, key)
		local a, c, d = table.unpack(part.center)
		mesh.CFrame = rb.CFrame.new(a, d, c) * rb.CFrame.Angles(0, math.pi, 0)
		mesh.Anchored = true
		mesh.CanQuery, mesh.CanTouch, mesh.CanCollide = false, false, false
		mesh.Color = rb.Color3.new(1, 1, 1)
		mesh.Material = if mode == "Glow" then rb.Enum.Material.Neon else rb.Enum.Material.SmoothPlastic
		mesh.Transparency = if mode == "Lens" then 0.64 else 0
		mesh.CastShadow = mode == "Shell"
		mesh:SetAttribute("Module", module)
		mesh.Parent = level
	end
	level:SetAttribute("PartCount", #level:GetChildren())
end
fs.writeFile(root .. "BaseV04.rbxm", rb.serializeModel({ folder }))
