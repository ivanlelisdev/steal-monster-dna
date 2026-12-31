local tags = game:GetService("CollectionService")
local lighting = game:GetService("Lighting")
local cycle = require(game.ReplicatedStorage.Shared.FieldCycle)
local K = require(script.Parent.Kit)

return function(hud, remote)
	local ranks, names, titles
	local function refresh(node)
		local i = node:GetAttribute("Slot")
		if not i or not ranks then return end
		local rank = ranks[i]
		node:SetAttribute("Available", rank > 0)
		node:SetAttribute("Rarity", rank)
		node:SetAttribute("Title", titles[node:GetAttribute("Kind")][names[i]])
	end
	tags:GetInstanceAddedSignal("Specimen"):Connect(refresh)
	remote.OnClientEvent:Connect(function(cmd, a, b, c)
		if cmd == "stock" then
			ranks, names, titles = a, b, c
		elseif cmd == "depleted" and ranks then
			ranks[a] = 0
		else
			return
		end
		for _, node in tags:GetTagged("Specimen") do refresh(node) end
	end)

	local panel = K.box(hud, 0, 0, 182, 44, K.panel, 3)
	panel.Name = "FieldClock"
	panel.AnchorPoint = Vector2.one
	panel.Position = UDim2.new(1,-12,1,-12)
	if game:GetService("UserInputService").TouchEnabled then
		panel.AnchorPoint = Vector2.new(.5,1)
		panel.Position = UDim2.new(.5,0,1,-76)
	end
	local phase = K.label(panel,"",6,3,84,36,20,K.gold)
	local timer = K.label(panel,"",92,3,84,36,24)
	local bar = K.box(panel,7,39,168,3,K.gold)
	local board = K.box(hud,0,0,270,68,K.panel,3)
	board.Name = "DawnCountdown"
	board.AnchorPoint = Vector2.new(.5,.5)
	board.Visible = false
	board.UIStroke.Color = K.blue
	K.label(board,"BIOMES CLOSED",8,3,254,27,21,K.blue)
	local countdown = K.label(board,"",8,30,254,34,25)
	local daytime = lighting.ClockTime
	local previous
	game:GetService("RunService").PreRender:Connect(function()
		if not previous then return end
		local camera = workspace.CurrentCamera
		if not camera then return end
		local point, visible = camera:WorldToScreenPoint(Vector3.new(0,6,1))
		board.Visible = visible and point.Z < 65
		if board.Visible then
			board.Position = UDim2.fromScale(point.X/hud.AbsoluteSize.X,point.Y/hud.AbsoluteSize.Y)
		end
	end)
	local function update()
		local closed, _, left = cycle.phase(workspace:GetServerTimeNow())
		local clock = string.format("%02d:%02d",math.floor(left/60),left%60)
		if previous ~= closed then
			previous = closed
			board.Visible = false
			phase.Text = closed and "NIGHT" or "DAY"
			phase.TextColor3 = closed and K.blue or K.gold
			K.tween(lighting,{ClockTime=closed and 0 or daytime},.8)
		end
		timer.Text = clock
		timer.TextColor3 = if not closed and left<=30 then Color3.fromRGB(255,116,74) else Color3.new(1,1,1)
		bar.BackgroundColor3 = phase.TextColor3
		bar.Size = UDim2.fromOffset(168*left/(closed and cycle.night or cycle.day),3)
		countdown.Text = "Opens in "..clock
		task.delay(.2, update)
	end
	update()
end
