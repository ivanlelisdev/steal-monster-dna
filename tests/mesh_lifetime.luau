-- Studio client, Play mode. Server removal can detach a rig without firing Destroying.
local models = require(game.ReplicatedStorage.Shared.Models)
local rigs = {}
for i = 1, 22 do
	local rig = models.make(31, 1)
	rig.Parent = workspace
	local skin = assert(rig:WaitForChild("Sculpt", 3), "Missing gorilla " .. i)
	assert(skin.Mouth.TextureContent ~= Content.none)
	rig.Parent = nil
	task.wait()
	assert(not skin.Parent, "Detached rig retained its mesh")
	rig:Destroy()
end

for i = 1, 10 do
	local rig = models.make(31, 1)
	rig.Parent = workspace
	rigs[i] = rig
end
for i, rig in rigs do
	local skin = assert(rig:WaitForChild("Sculpt", 3), "Missing concurrent gorilla " .. i)
	assert(skin.Mouth.TextureContent ~= Content.none)
	assert(skin.Head.MeshContent.Object == rigs[1].Sculpt.Head.MeshContent.Object)
end
for _, rig in rigs do rig:Destroy() end
return "22 detached and 10 concurrent gorillas passed"
