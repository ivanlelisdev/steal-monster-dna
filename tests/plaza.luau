-- Run on the client in Studio Play after the plaza loads.
local island = workspace:WaitForChild("Island")
for menu, pos in { Trails = 48, Leaders = 70, Sell = -48, Hybrid = -92, Fusion = -70 } do
	local model = assert(island:WaitForChild(menu .. "Station", 15), menu)
	local bounds, size = model:GetBoundingBox()
	assert(math.abs(bounds.X - pos) < 0.01 and math.abs(size.X - 19) < 0.25, menu)
	assert(math.abs(bounds.Y - size.Y / 2) < 0.05, menu)
	for _, part in model:GetChildren() do
		assert(part:IsA("MeshPart") and part.Anchored and not part.CanCollide and part.Transparency == 0, menu)
	end
	for _, part in island[menu]:GetDescendants() do
		if part:IsA("BasePart") then
			assert(part.LocalTransparencyModifier == 1, menu)
		end
	end
	local prompts = 0
	for _, part in island:GetChildren() do
		if part:FindFirstChildOfClass("ProximityPrompt") and part.Position == Vector3.new(pos, 1, 21) then
			prompts += 1
		end
	end
	assert(prompts == 1, menu)
end
assert(#island.LiveRankings.ServerRanks:GetChildren() == 15)
