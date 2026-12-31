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
	-- The plaza faces the +Z side of the gate. Keep the lettering on its plane.
	local surface = K.new("SurfaceGui",game.Players.LocalPlayer.PlayerGui,{
		Name="DawnCountdown", Face=Enum.NormalId.Back, ResetOnSpawn=false,
		SizingMode=Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize=Vector2.new(1400,600),
		LightInfluence=0, Brightness=1.4, Enabled=false,
	})
	local function bind(part)
		if part.Name=="GrasslandsGate" then surface.Adornee=part end
	end
	workspace.ChildAdded:Connect(bind)
	surface.Adornee=workspace:FindFirstChild("GrasslandsGate")
	local gold = Color3.fromRGB(255,211,99)
	local heading = K.label(surface,"OPENS IN",590,450,220,31,27,gold)
	local countdown = K.label(surface,"",495,479,410,105,100)
	heading.UIStroke.Thickness = 3
	countdown.UIStroke.Thickness = 5
	for _,x in {480,780} do
		K.box(surface,x,464,140,4,gold)
	end
	local daytime = lighting.ClockTime
	local previous
	local function update()
		local closed, _, left = cycle.phase(workspace:GetServerTimeNow())
		local clock = string.format("%02d:%02d",math.floor(left/60),left%60)
		if previous ~= closed then
			previous = closed
			surface.Enabled = closed
			script.Parent:SetAttribute("Night",closed)
			phase.Text = closed and "NIGHT" or "DAY"
			phase.TextColor3 = closed and K.blue or K.gold
			K.tween(lighting,{ClockTime=closed and 0 or daytime},.8)
		end
		timer.Text = clock
		timer.TextColor3 = if not closed and left<=30 then Color3.fromRGB(255,116,74) else Color3.new(1,1,1)
		bar.BackgroundColor3 = phase.TextColor3
		bar.Size = UDim2.fromOffset(168*left/(closed and cycle.night or cycle.day),3)
		countdown.Text = clock
		task.delay(.2, update)
	end
	update()
end
