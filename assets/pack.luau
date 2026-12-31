-- Convert the evaluated Blender objects to a self-contained Studio model.
local fs = require("@lune/fs")
local rb = require("@lune/roblox")
local groups = require("@lune/serde").decode("json", fs.readFile("assets/Island.json"))
groups.Daily = nil -- Older Blender scenes still include the retired kiosk.
local island = rb.Instance.new("Model")
island.Name = "Island"
local shapes = { box = rb.Enum.PartType.Block, ball = rb.Enum.PartType.Ball, cylinder = rb.Enum.PartType.Cylinder }
local materials = {
	glow = rb.Enum.Material.Neon,
	glass = rb.Enum.Material.Glass,
	studs = rb.Enum.Material.Plastic,
	plastic = rb.Enum.Material.SmoothPlastic,
}
local keys = {}
for key in groups do
	table.insert(keys, key)
end
table.sort(keys)
for _, key in keys do
	local model = rb.Instance.new("Model")
	model.Name = key
	model.Parent = island
	for i, t in groups[key] do
		local shape, hex, style, solid = table.unpack(t, 1, 4)
		local part = rb.Instance.new(if shape == "wedge" then "WedgePart" else "Part")
		part.Name = key .. " " .. i
		-- Native Ball forces one diameter. Keep the lodge crest and cushions elliptical.
		if key == "Paddocks" and shape == "ball" and math.max(t[8], t[9], t[10]) - math.min(t[8], t[9], t[10]) > 0.001 then
			local mesh = rb.Instance.new("SpecialMesh")
			mesh.MeshType = rb.Enum.MeshType.Sphere
			mesh.Parent = part
		elseif shape ~= "wedge" then
			part.Shape = assert(shapes[shape])
		end
		part.Size = rb.Vector3.new(t[8], t[9], t[10])
		part.CFrame = rb.CFrame.new(t[5], t[6], t[7], table.unpack(t, 11, 19))
		part.Color = rb.Color3.fromHex(hex)
		part.Material = assert(materials[style])
		if style == "glass" then
			part.Transparency = 0.56
		end
		part.TopSurface = if style == "studs" then rb.Enum.SurfaceType.Studs else rb.Enum.SurfaceType.Smooth
		part.BottomSurface = rb.Enum.SurfaceType.Smooth
		part.Anchored = true
		part.CanCollide = solid
		part.CanTouch = false
		part.CanQuery = solid
		part.CastShadow = style ~= "glow" and part.Size.Magnitude > 1.4
		part.Parent = model
	end
end
require("./landscape")(island)
local clearance = require("./faceClearance")
print(clearance(island, true), "overlapping face axes adjusted")
local output = rb.serializeModel({ island })
local test = rb.deserializeModel(output)[1]
assert(clearance(test, false) == 0, "Unresolved overlapping island faces")
assert(#test:GetDescendants() == #island:GetDescendants())
fs.writeFile("assets/Island.rbxm", output)
print(#test:GetDescendants(), "instances")
