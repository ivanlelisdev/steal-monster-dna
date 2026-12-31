local tags = game:GetService("CollectionService")
local library = game.ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Static")
local active = {}

local function build(tier, art)
	for _, data in library:WaitForChild("Mill"..tier,10):GetChildren() do
		local p = data:Clone()
		p.Parent = art
		p.CFrame += data:GetAttribute("Rest").Position
		if p.Name == "Glow" or p.Name == "Arrow" then
			p.Material = Enum.Material.Neon
			p.Color = Color3.fromRGB(205, 205, 205)
			p.CastShadow = false
		elseif p.Name == "Metal" then
			p.Material = Enum.Material.Metal
		end
		if p.Name == "Arrow" then
			for step = 0, 3 do
				local mark = if step == 0 then p else p:Clone()
				mark:SetAttribute("Step", step)
				mark.Position = Vector3.new(0, 1.18, -4.16 + 2.08 * step)
				mark.Parent = art
			end
		end
		task.wait()
	end
	art.PrimaryPart = assert(art:FindFirstChild("Shell"))
	art.PrimaryPart.PivotOffset = art.PrimaryPart.CFrame:Inverse()
end

local function release(tier, entry)
	if entry.users > 0 then return end
	active[tier] = nil
	entry.art:Destroy()
end

local function install(machine, entry)
	local art = entry.art:Clone()
	local tier = machine:GetAttribute("Tier")
	entry.users += 1
	art.Destroying:Once(function()
		entry.users -= 1
		release(tier, entry)
	end)
	local anchor = machine:GetAttribute("Anchor")
	art:PivotTo(CFrame.new(anchor - Vector3.yAxis * 0.11))
	art:SetAttribute("Start", anchor + Vector3.new(0, 1.07, -4.16))
	for _, part in art:GetChildren() do
		if part.Name == "Arrow" then part:AddTag("BeltMark") end
	end
	local function hide(p)
		if p:IsA("BasePart") and p.Name ~= "Upgrade" then p.LocalTransparencyModifier = 1 end
	end
	machine.ChildAdded:Connect(hide)
	for _, p in machine:GetChildren() do hide(p) end
	art.Parent = machine
	art.AncestryChanged:Connect(function()
		if art.Parent and not art:IsDescendantOf(game) then art:Destroy() end
	end)
end

local function refresh(machine)
	if not machine.Parent or machine:FindFirstChild("V2") then return end
	local tier = machine:GetAttribute("Tier")
	local entry = active[tier]
	if entry then
		if entry.ready then install(machine, entry) end
		return
	end
	local art = Instance.new("Model")
	entry = { users = 0, art = art, ready = false }
	active[tier] = entry
	art.Name = "V2"
	local ok, err = pcall(build, tier, art)
	entry.ready = ok
	if ok then
		for _, other in tags:GetTagged("TrainingMachine") do
			if other:GetAttribute("Tier") == tier and not other:FindFirstChild("V2") then
				install(other, entry)
			end
		end
	else
		warn("Treadmill mesh unavailable", tier, err)
	end
	release(tier, entry)
end
tags:GetInstanceAddedSignal("TrainingMachine"):Connect(refresh)
for _, machine in tags:GetTagged("TrainingMachine") do task.defer(refresh, machine) end
