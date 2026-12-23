-- Run in a Studio Play client.
local equip = require(game.Players.LocalPlayer.PlayerScripts.Lab.TrailFX)
local root = Instance.new("Part", workspace)
root.Anchored = true
local terrainCount = #workspace.Terrain:GetChildren()
for id in ipairs(require(game.ReplicatedStorage.Shared.Config).trails) do
	local fx = equip(root, id, 3)
	for i = 0, 15 do
		root.Position = Vector3.new(math.min(i, 8) * 2, 900, math.max(i - 8, 0) * 2)
		fx.step(root.Position, i * 0.05)
	end
	assert(fx.strands[1].t.Enabled and fx.particles[1].Enabled)
	assert(fx.strands[1].t.Lifetime < 0.5)
	assert(root:FindFirstChildWhichIsA("Beam", true).Enabled)
	if id == 4 then
		assert(#workspace.Terrain:GetChildren() > terrainCount)
	end
	fx.step(root.Position, 1)
	assert(not root:FindFirstChildWhichIsA("Beam", true).Enabled)
	assert(not fx.particles[1].Enabled and not fx.strands[1].t.Enabled)
	fx.step(root.Position + Vector3.xAxis, 1.1)
	assert(fx.particles[1].Enabled)
	fx.step(root.Position + Vector3.xAxis * 50, 1.15)
	assert(not fx.particles[1].Enabled)
	fx.clear()
	assert(#root:GetChildren() == 0 and #workspace.Terrain:GetChildren() == terrainCount)
end
root:Destroy()
return "Trails passed"
