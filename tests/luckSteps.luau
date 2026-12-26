-- Run on a Studio client while idle, outside extraction.
local p = game.Players.LocalPlayer
local hud = p.PlayerGui.Splice.Frame
local hits = 0
local ui = require(p.PlayerScripts.Lab.Siphon)(hud, p, { Effects = true }, function()
	hits += 1
end)
local children = hud:GetChildren()
local tag = children[#children]
local node = Instance.new("Part")
node.Anchored = true
node.CanCollide = false
node.Transparency = 1
node.Position = p.Character.HumanoidRootPart.Position + Vector3.new(0, 0, -10)
node:SetAttribute("Rarity", 4)
node.Parent = workspace
local start = workspace:GetServerTimeNow()
ui.start(node, start, 0.5)
local prev = 0
local ticks = 0
while workspace:GetServerTimeNow() - start < 4 do
	ui.tick()
	local scale = workspace.LocalSiphon["DNA Capsule"]:GetScale()
	if scale ~= prev then
		ticks += 1
		assert(scale > prev and tag.UIScale.Scale >= scale - 0.001)
		prev = scale
	end
	game:GetService("RunService").RenderStepped:Wait()
end
ui.clear()
ui.start(node, workspace:GetServerTimeNow() - 3, 0.999999)
ui.tick()
assert(workspace.LocalSiphon["DNA Capsule"]:GetScale() < 1.61 and hits == 4)
ui.clear()
node:Destroy()
tag:Destroy()
assert(ticks == 4)
return "passed"
