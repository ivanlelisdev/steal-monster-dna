local fs = require("@lune/fs")
local rb = require("@lune/roblox")
local layout = require("../shared/Layout")
local scene = rb.deserializeModel(fs.readFile("assets/Island.rbxm"))[1]
local gameFile = rb.deserializePlace(fs.readFile("StealMonsterDNA.rbxl"))
local lighting = gameFile.Lighting
-- Studio migrates older place settings on load, so check the serialized renderer too.
assert(lighting.Technology.Name == "Future" and lighting.GlobalShadows)
assert(lighting.Highlights:IsA("BloomEffect") and lighting.Daylight:IsA("ColorCorrectionEffect"))
assert(lighting.FogEnd > layout.depth and lighting.FogStart > 0)
local place = gameFile.Workspace.Island
assert(require("../assets/faceClearance")(place, false) == 0, "Overlapping island faces")
local count = 0
for _, group in scene:GetChildren() do
	local saved = place:FindFirstChild(group.Name)
	assert(saved and #saved:GetChildren() == #group:GetChildren(), group.Name)
	local names = {}
	for _, part in saved:GetChildren() do
		names[part.Name] = part
	end
	for _, part in group:GetChildren() do
		local copy = names[part.Name]
		assert(copy and copy.Anchored and (copy.CFrame.Position - part.CFrame.Position).Magnitude < 0.005, part.Name)
		count += 1
	end
end
for i, center in layout.centers do
	local floor = scene["Zone" .. i]:GetChildren()[1]
	assert(
		floor.CanCollide
			and math.abs(floor.Size.Z - layout.span) < 0.01
			and math.abs(floor.Size.X - layout.width) < 0.01
	)
	assert(math.abs(center.Z - floor.CFrame.Position.Z) < layout.span / 2)
end
print(count, "Blender objects verified")
