local layout = require("../shared/Layout")
for i in layout.centers do
	local chunks = require("../shared/Landscape/Zone" .. i)
	local triangles = 0
	for _, entry in chunks do
		local data, center, poses = table.unpack(entry)
		local vertices = #data[4] / 8
		local count = math.floor(#data[5] * 0.75 / 7)
		assert(#center == 3 and vertices > 0 and vertices <= 60000)
		assert(count > 0 and count <= 8500 and #data[3] <= 256)
		for _, pose in poses do
			assert((#pose == 5 or #pose == 7) and pose[5] > 0)
		end
		triangles += count
	end
	assert(triangles > 0 and triangles < 15000, "Landscape exceeds tested per-zone mesh budget")
	print(i, triangles)
end

-- A failed mesh build must never reveal the previous island, even before LocalScripts run.
local rb = require("@lune/roblox")
local island = rb.deserializeModel(require("@lune/fs").readFile("assets/Island.rbxm"))[1]
for i in layout.centers do
	local scenery = 0
	for _, p in island["Zone" .. i]:GetChildren() do
		if p.CanCollide then
			if p.CFrame.Position.Y >= 0 then
				assert(p.Transparency == 1, p.Name)
			end
		else
			assert(p.Name:match("^Vista") and not p.CanQuery and not p.CanTouch, p.Name)
			scenery += 1
		end
	end
	assert(scenery > 0)
end

local parts = rb.deserializeModel(require("@lune/fs").readFile("shared/Landscape/Parts.rbxm"))[1]
local expected = 0
for i in layout.centers do
	for j, batch in require("../shared/Landscape/Zone" .. i) do
		local p = parts[string.format("Zone%d_%02d_%s", i, j - 1, batch[1][1])]
		assert(p:IsA("MeshPart") and p.MeshId:match("^rbxassetid://%d+$"))
		assert(p.TextureID == "rbxassetid://96383214823314" and p.Anchored and p.DoubleSided)
		assert(not p.CanCollide and not p.CanQuery and not p.CanTouch)
		assert((p.Size * 0.28 - p.InitialSize).Magnitude < 0.001)
		expected += 1
	end
end
assert(#parts:GetChildren() == expected)
