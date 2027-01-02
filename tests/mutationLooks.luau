-- Studio Play client. Exercise both Blender atlases and color-only exports.
local shared = game.ReplicatedStorage.Shared
local models = require(shared.Models)
local config = require(shared.Config)
local looks = require(shared.MutationLook)
for _,variant in config.mutations do
	local paint = looks.palette(variant)
	if paint then
		assert(paint(Color3.new()) == Color3.new())
		assert(paint(Color3.fromRGB(40,55,121)) ~= Color3.fromRGB(40,55,121))
	end
end
for _,id in {4,3,1,7,10} do
	local rigs = {}
	for i,mutation in {1,2,2} do
		local m = models.make(id,mutation)
		m.Parent = workspace
		local skin = assert(m:WaitForChild("Sculpt",10))
		local first = rigs[1] and rigs[1].Sculpt:GetChildren()[1] or skin:GetChildren()[1]
		local part = skin[first.Name]
		assert(part.MeshId == first.MeshId)
		if i > 1 then
			assert(part.Material == Enum.Material.Metal)
			local fx = require(shared.MutationFX)
			for _,visible in {true,false,true} do
				fx(skin,mutation,1,visible)
				assert(skin:FindFirstChild("MutationArc",true).Enabled == visible)
				assert(skin:FindFirstChild("MutationFX",true).Enabled == visible)
				assert(skin:FindFirstChild("MutationEdge",true).Enabled == visible)
			end
			assert(part.TextureID:match("^rbxassetid://%d+$") and part.TextureID ~= first.TextureID)
			if i == 3 then
				assert(part.TextureID == rigs[2].Sculpt[first.Name].TextureID)
				rigs[2]:Destroy()
				task.wait()
				assert(part.TextureID ~= "")
			end
		end
		rigs[i] = m
		for _,pose in {"idle","walk","run","idle"} do
			for frame=1,12 do models.animate(m,pose,frame/12) end
		end
	end
	for _,m in rigs do m:Destroy() end
	task.wait()
end
local fx = require(shared.MutationFX)
for id,variant in config.mutations do
	if id == 1 then continue end
	local rig = models.make(4,id)
	rig.Parent = workspace
	local skin = assert(rig:WaitForChild("Sculpt",10),variant.name)
	local row = require(shared.MutationTextures)[id]
	if row then
		assert(skin.Head.TextureID == "rbxassetid://"..row.Skybeak)
	else
		assert(skin.Head.TextureID == shared.Static.Pet4.Head.TextureID)
	end
	local before = skin:GetExtentsSize()
	fx(skin,id,1,true,false)
	assert(not skin:FindFirstChild("MutationEdge",true))
	for _,close in {true,false,true} do
		fx(skin,id,3.1,true,close)
		assert(skin:FindFirstChild("MutationEdge",true).Enabled == close,variant.name)
	end
	assert((skin:GetExtentsSize()-before).Magnitude < .001,variant.name)
	rig:Destroy()
	task.wait()
end
return "Mutation checks passed"
