-- Run in Studio on server and client before yielding to the mesh builder.
local shared = game.ReplicatedStorage.Shared
local models = require(shared.Models)
local count = 0
for id, species in require(shared.Config).creatures do
	local rig = models.make(id,1)
	assert(shared.Geometry:FindFirstChild(tostring(id)), species.name)
	for _,part in rig:GetDescendants() do
		if part:IsA("BasePart") then
			assert(part.Transparency == 1, part:GetFullName())
		end
	end
	rig:Destroy()
	count += 1
end
return count
