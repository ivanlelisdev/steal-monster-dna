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
node:SetAttribute("Zone", 1)
node:SetAttribute("Rarity", 1)
node.Parent = workspace
local start = workspace:GetServerTimeNow()
ui.start(node, start, 0.4)
local prev = 0
local glass, initialHeight, previousFrame, lastTick
local rates, durations = {}, {}
local ticks = 0
while workspace:GetServerTimeNow() - start < 4 do
	ui.tick()
	local model = workspace.LocalSiphon["DNA Capsule"]
	if not glass then
		for _, part in model:GetChildren() do
			if part.Transparency > 0 then glass = part break end
		end
		initialHeight = glass.Size.X
	end
	local scale = model:GetScale()
	local now = workspace:GetServerTimeNow()
	local frame = workspace.CurrentCamera.CFrame:ToObjectSpace(glass.CFrame)
	assert(math.abs(glass.Size.X / initialHeight - scale) < 0.001)
	if scale ~= prev then
		ticks += 1
		assert(scale >= ({1, 1.4, 1.7, 1.9})[ticks] and tag.UIScale.Scale >= 1)
		prev = scale
		rates[ticks], durations[ticks] = 0, 0
	elseif now - lastTick < 0.15 then
		local _, angle = previousFrame:ToObjectSpace(frame):ToAxisAngle()
		rates[ticks] += angle
		durations[ticks] += now - lastTick
	end
	previousFrame, lastTick = frame, now
	game:GetService("RunService").RenderStepped:Wait()
end
ui.clear()
assert(hits == 3)
node:SetAttribute("Zone", 5)
node:SetAttribute("Rarity", 18)
ui.start(node, workspace:GetServerTimeNow() - 3, 0.999999)
ui.tick()
assert(workspace.LocalSiphon["DNA Capsule"]:GetScale() <= 2.5 and hits == 5)
ui.clear()
node:Destroy()
tag:Destroy()
assert(ticks == 4)
for i = 1, 3 do rates[i] /= durations[i] end
assert(rates[1] < rates[2] and rates[2] < rates[3])
return table.concat(rates, ", ", 1, 3)
