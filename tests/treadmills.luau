-- Studio Play client. Load each tier on a temporary local stand without buying upgrades.
local tags = game:GetService("CollectionService")
local source = assert(tags:GetTagged("TrainingMachine")[1])
local cfg = require(game.ReplicatedStorage.Shared.Config)
local anchor = source:GetAttribute("Anchor") + Vector3.new(0, 20, 0)
local checked = 0
for i, tier in cfg.treadmill do
	local stand = Instance.new("Model")
	stand.Name = tier.name
	stand:SetAttribute("Tier", i)
	stand:SetAttribute("Anchor", anchor)
	stand:AddTag("TrainingMachine")
	stand.Parent = workspace
	local art = stand:WaitForChild("V2", 12)
	assert(art, tier.name)
	local arrows = 0
	for _, p in art:GetChildren() do
		assert(p:IsA("MeshPart") and not p.CanCollide and not p.CanQuery)
		assert((p.Position - anchor).Magnitude < 12, p.Name)
		if p.Name == "Arrow" then arrows += 1 end
	end
	assert(arrows == 4)
	local pos = art.Arrow.Position
	task.wait(0.18)
	assert(pos ~= art.Arrow.Position, tier.name)
	stand:Destroy()
	checked += 1
end
return checked
