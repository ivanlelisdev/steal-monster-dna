local Players = game:GetService("Players")
local FX = require(script.Parent.TrailFX)
local active = {}
local function clear(player)
	local state = active[player]
	if state then
		state.folder:Destroy()
		active[player] = nil
	end
end
Players.PlayerRemoving:Connect(clear)
while task.wait(1 / 30) do
	local camera = workspace.CurrentCamera
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local id = root and root:GetAttribute("TrailId")
		if not id or id == 0 or not camera or (root.Position - camera.CFrame.Position).Magnitude > 130 then
			clear(player)
			continue
		end
		local state = active[player]
		if not state or state.root ~= root or state.id ~= id then
			clear(player)
			state = FX.new(id, camera)
			state.id, state.root, state.path = id, root, {}
			active[player] = state
		end
		local path = state.path
		local hum = char:FindFirstChildOfClass("Humanoid")
		local hip = hum and hum.HipHeight or 0
		local pos = root.Position - Vector3.yAxis * (root.Size.Y / 2 + (hip > 0 and hip or 2) - 0.31)
		local dist = path[1] and (pos - path[1]).Magnitude or 0
		if dist > 12 then
			table.clear(path)
		end
		if not path[1] or dist >= 1 then
			local start = path[1]
			if not start then
				table.insert(path, pos)
			else
				for j = 1, math.floor(dist) do
					table.insert(path, 1, start:Lerp(pos, j / dist))
					if #path > FX.length + 1 then
						table.remove(path)
					end
				end
			end
			state.moved = os.clock()
		elseif os.clock() - state.moved > 0.12 then
			if #path == 1 then
				continue
			end
			table.remove(path)
		else
			continue
		end
		state.draw(path)
	end
end
