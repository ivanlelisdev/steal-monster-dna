local Players = game:GetService("Players")
local equip = require(script.Parent.TrailFX)
local active = {}
local function clear(player)
	local state = active[player]
	if state then
		state.clear()
		active[player] = nil
	end
end
Players.PlayerRemoving:Connect(clear)
script.Parent:GetAttributeChangedSignal("Graphics"):Connect(function()
	for player in active do clear(player) end
end)
while game:GetService("RunService").PreRender:Wait() do
	local camera = workspace.CurrentCamera
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		local id = root and root:GetAttribute("TrailId")
		if not id or id == 0 or not hum or not camera or (root.Position - camera.CFrame.Position).Magnitude > 130 then
			clear(player)
			continue
		end
		local state = active[player]
		if not state or state.root ~= root or state.id ~= id then
			clear(player)
			local height = root.Size.Y / 2 + (hum.HipHeight > 0 and hum.HipHeight or 2)
			state = equip(root, id, height)
			if not root.Parent or not player.Parent then
				state.clear()
				continue
			end
			state.id, state.root, state.offset = id, root, Vector3.yAxis * (height - 0.38)
			active[player] = state
		end
		state.step(root.Position - state.offset, os.clock())
	end
end
