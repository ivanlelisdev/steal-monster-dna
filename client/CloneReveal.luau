local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local Run = game:GetService("RunService")
local GS = game:GetService("GuiService")
local new, box, label = K.new, K.box, K.label
local aqua = Color3.fromHex("37F5FF")
local white = Color3.new(1, 1, 1)

local chamber = require(script.Parent.CloneChamber)

local function shock(parent, color, diameter)
	local ring = box(parent,300,238,74,74,color)
	ring.AnchorPoint = Vector2.one*.5
	ring.BackgroundTransparency = 1
	new("UICorner",ring,{CornerRadius=UDim.new(.5,0)})
	local edge = new("UIStroke",ring,{Color=color,Thickness=10})
	K.tween(ring,{Size=UDim2.fromOffset(diameter,diameter)},.38)
	K.tween(edge,{Thickness=1,Transparency=1},.38).Completed:Once(function() ring:Destroy() end)
end

local function pop(parent, color)
	shock(parent, white, 410)
	local rays = box(parent, 300, 238, 420, 420, color)
	rays.AnchorPoint = Vector2.one * 0.5
	rays.BackgroundTransparency = 1
	for i = 1, 18 do
		local a = i * math.pi / 9
		local ray = box(rays, 210 + 107 * math.cos(a), 210 + 107 * math.sin(a), 192, 19, color)
		ray.AnchorPoint = Vector2.one * 0.5
		ray.Rotation = math.deg(a)
		new("UIGradient", ray, { Transparency = NumberSequence.new(0.12, 1) })
	end
	game:GetService("TweenService")
		:Create(rays, TweenInfo.new(24, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Rotation = 360 })
		:Play()
	local count = 2 ^ ((script.Parent:GetAttribute("Graphics") or 3) + 2)
	for i = 1, count do
		local a = i * math.pi * 2 / count
		local x, y = math.cos(a), math.sin(a)
		local p = box(
			parent,
			300 + 80 * x,
			260 + 80 * y,
			if i % 2 == 0 then 60 else 14,
			if i % 2 == 0 then 6 else 14,
			if i % 3 == 0 then white else color
		)
		p.AnchorPoint = Vector2.one * 0.5
		p.Rotation = math.deg(a)
		K.tween(
			p,
			{
				Position = UDim2.fromOffset(300 + 340 * x, 260 + 260 * y),
				BackgroundTransparency = 1,
				Rotation = p.Rotation + (i % 2) * 160,
			},
			0.58
		)
	end
end

return function(layer, pet, fresh, render, play, settings, done, guided, candidates)
	local species = C.creatures[pet.id]
	local rarity = C.rarities[C.petRarity(pet)]
	local stage = box(layer, 0, 0, 600, 530, K.ink)
	stage.AnchorPoint = Vector2.one * 0.5
	stage.Position = UDim2.fromScale(0.5, 0.5)
	stage.BackgroundTransparency = 1
	local title = label(stage, "CLONING", 0, 12, 600, 66, 53, aqua)
	title.ZIndex = 5
	local status = label(stage, C.zones[species.zone].name .. " DNA", 0, 76, 600, 30, 23)
	status.ZIndex = 5
	local skip = not settings.Effects and not fresh
	local action
	layer:SetAttribute("FirstScan",fresh)
	local function focus(button)
		if game:GetService("UserInputService").GamepadEnabled then
			GS.SelectedObject = button
		end
	end
	if not fresh and not skip then
		action = K.button(stage, "Skip", 210, 465, 180, 47, K.blue, function()
			skip = true
		end)
		action.ZIndex = 6
		focus(action)
	end
	local function specimen(id, mutation)
		local vp = render(stage, id, mutation, 138, 139, 324, 224, 1.06)
		vp.Visible = false
		-- Darken the viewport lighting and its independent fallback image before either can draw.
		vp.Ambient = Color3.new()
		vp:SetAttribute("KeyLight",vp.LightColor)
		vp.LightColor = Color3.new()
		vp.ImageColor3 = Color3.new()
		local portrait = vp:FindFirstChildOfClass("ImageLabel")
		if portrait then portrait.ImageColor3 = Color3.new() end
		vp.ZIndex = 3
		return vp
	end
	local prize = specimen(pet.id, pet.mutation)
	local mutation = pet.mutation ~= 1 and C.mutations[pet.mutation]
	local accent = mutation and mutation.color or rarity.color
	local power = math.min(C.petRarity(pet)/7,1)
	if not skip then
		local mode = if C.petRarity(pet)>=8 then "Forge" elseif mutation then "Storm" else "Liquid"
		local update,release=chamber(stage,mode)
		local function waitFor(seconds,preview,locked)
			local start=os.clock()
			local lens=preview.CurrentCamera
			local model=preview:FindFirstChildOfClass("Model")
			local origin,center
			repeat
				if skip or not layer.Parent then break end
				local f=math.min(1,(os.clock()-start)/seconds)
				if settings.Effects then
					update(locked)
					preview.Position=UDim2.fromOffset(176,177-5*math.sin(f*math.pi))
					if not origin and model and model:FindFirstChild("Sculpt") then
						origin=lens.CFrame
						center=model.Sculpt:GetBoundingBox().Position
					end
					if origin then
						local yaw=if locked then .28*(1-f) else .16*math.sin(f*math.pi)
						lens.CFrame=CFrame.new(center)*CFrame.Angles(0,yaw,0)*(origin-center)
					end
				end
				Run.RenderStepped:Wait()
			until f>=1
			if origin then lens.CFrame=origin end
		end
		title.Text=string.upper(rarity.name)
		title.TextColor3=rarity.color:Lerp(white,.18)
		status.Text="Scanning DNA..."
		play(.84,"lock",.45)
		local pool=table.clone(if candidates and #candidates>0 then candidates else {pet.id})
		local previews={}
		-- Bound concurrent preview meshes on low-memory devices.
		for i=1,math.min(3,#pool) do
			local id=table.remove(pool,math.random(#pool))
			local vp=if id==pet.id then prize else specimen(id,1)
			vp.Size=UDim2.fromOffset(248,206)
			vp.Position=UDim2.fromOffset(176,177)
			table.insert(previews,vp)
		end
		update(false)
		local previous=0
		for i=1,10 do
			if skip or not layer.Parent then break end
			local slot=math.random(#previews)
			if slot==previous and #previews>1 then slot=slot%#previews+1 end
			previous=slot
			local icon=previews[slot]
			icon.Visible=true
			play(.75+i*.105,"tick",.25)
			if i==4 or i==8 then
				play(if mode=="Liquid" then .83 elseif mode=="Storm" then 1.72 else 1.32,"ping",.25)
			end
			if i==6 or i==9 then play(.85+i*.06,"bass",.26) end
			waitFor(.095+.003*i*i,icon,false)
			icon.Visible=false
		end
		for _,vp in previews do if vp~=prize then vp:Destroy() end end
		if not layer.Parent then return end
		if not skip then
			status.Text="DNA locked!"
			play(1.2,"lock",.55)
			prize.Visible=true
			prize.Size=UDim2.fromOffset(248,206)
			prize.Position=UDim2.fromOffset(176,177)
			waitFor(.42,prize,true)
		end
		if not layer.Parent then return end
		release()
		if not skip and settings.Effects then
			pop(stage, rarity.color)
			play(1.05-power*.32,"bass",.6)
			play(1.12+power*.18,"ping",.36)
			if settings.Shake then
				stage.Position = UDim2.new(.5,0,.5,7+power*5)
				K.tween(stage,{Position=UDim2.fromScale(.5,.5)},.13)
			end
		end
	end
	if not layer.Parent then
		return
	end
	title.Text = string.upper(rarity.name)
	title.TextColor3 = rarity.color:Lerp(white, 0.18)
	status.Text = fresh and "NEW DISCOVERY!" or ""
	prize.AnchorPoint = Vector2.one * 0.5
	prize.Position = UDim2.fromOffset(300, 238)
	prize.Size = UDim2.fromOffset(444, 280)
	prize.Ambient = Color3.fromRGB(187,188,210)
	prize.LightColor = prize:GetAttribute("KeyLight")
	local portrait=prize:FindFirstChildOfClass("ImageLabel")
	if portrait then portrait.ImageColor3=white end
	prize.ImageColor3 = white
	prize.Visible = true
	if not skip and settings.Effects then
		prize.ImageColor3 = rarity.color:Lerp(white,.44)
		K.tween(prize,{ImageColor3=white},.25)
		local scale = new("UIScale", prize, { Scale = 0.74 })
		game:GetService("TweenService")
			:Create(scale, TweenInfo.new(0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
			:Play()
	end
	if skip or not settings.Effects then play(1.6,"ping",.34) end
	local name = K.mutantName(label(stage, C.petName(pet), 10, 368, 580, 52, 41),pet.mutation)
	name.ZIndex = 5
	if not skip and settings.Effects then
		if mutation then
			task.delay(.44,function()
				if not name.Parent then return end
				shock(stage,accent,350)
				prize.Ambient = accent:Lerp(white,.42)
				K.tween(prize,{Ambient=Color3.fromRGB(187,188,210)},.32)
				local pulse = new("UIScale", name,{Scale=1.12})
				name.AnchorPoint=Vector2.one*.5
				name.Position=UDim2.fromOffset(300,394)
				K.tween(pulse,{Scale=1},.26)
				play(1.52,"ping",.4)
			end)
		end
		if fresh then
			task.delay(mutation and .62 or .21,function()
				if status.Parent then play(1.9,"ping",.3) end
			end)
		end
	end
	local odds = C.oddsLabel(pet)
	label(stage, "$" .. K.num(C.income(pet)) .. "/s", 0, odds and 414 or 419, 600, 30, 26, K.green).ZIndex = 5
	if odds then
		label(stage,"Base odds at 1× Luck  •  "..odds,0,441,600,22,20,K.gold).ZIndex = 5
	end
	layer:SetAttribute("FirstScan",nil)
	if action then action:Destroy() end
	local ok = K.button(stage, "Continue", guided and 213 or 115, 465, 174, 47, K.green, function()
		done(false)
	end)
	if not guided then K.button(stage, "View pets", 311, 465, 174, 47, K.blue, function()
		done(true)
	end) end
	focus(ok)
end
