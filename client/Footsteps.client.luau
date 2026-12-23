local Players = game:GetService("Players")
local equip = require(script.Parent.TrailFX)
local active = {}
local bloom = Instance.new("BloomEffect")
bloom.Name = "TrailBloom"
bloom.Size = 26
bloom.Threshold = 1.45
bloom.Intensity = 0
bloom.Parent = game:GetService("Lighting")
local function clear(player)
	local state = active[player]
	if state then
		state.clear()
		active[player] = nil
	end
end
Players.PlayerRemoving:Connect(clear)
while game:GetService("RunService").PreRender:Wait() do
	local glow = false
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
		if player == Players.LocalPlayer then
			glow = state.particles[1].Enabled
		end
	end
	bloom.Intensity += ((glow and 0.38 or 0) - bloom.Intensity) * 0.2
end
