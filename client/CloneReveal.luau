local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local Run = game:GetService("RunService")
local GS = game:GetService("GuiService")
local new, box, label = K.new, K.box, K.label
local aqua = Color3.fromHex("37F5FF")
local lime = Color3.fromHex("A4FF34")
local white = Color3.new(1, 1, 1)

-- A local 3D chamber keeps the live world behind the glass without taking over the camera.
local function chamber(parent)
	local view = new("ViewportFrame", parent, {
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Ambient = Color3.fromRGB(185, 201, 232),
		LightDirection = Vector3.new(-1, -1, -1),
	})
	local camera =
		new("Camera", view, { FieldOfView = 32, CFrame = CFrame.lookAt(Vector3.new(0, 1.2, 14), Vector3.zero) })
	view.CurrentCamera = camera
	local lid = new("Model", view, { Name = "Lid" })
	local function disc(group, y, height, width, color, alpha)
		return new("Part", group, {
			Shape = Enum.PartType.Cylinder,
			Anchored = true,
			Material = Enum.Material.SmoothPlastic,
			Size = Vector3.new(height, width, width),
			CFrame = CFrame.new(0, y, 0) * CFrame.Angles(0, 0, math.pi / 2),
			Color = color,
			Transparency = alpha or 0,
		})
	end
	for _, sign in { -1, 1 } do
		local group = sign == 1 and lid or view
		disc(group, sign * 2.53, 0.6, 5.18, K.ink)
		disc(group, sign * 2.52, 0.13, 5.21, aqua)
		disc(group, sign * 2.2, 0.12, 4.7, white)
		disc(group, sign * 2.07, 0.14, 4.44, lime)
		disc(group, sign * 2.92, 0.2, 4.62, K.panel)
	end
	local glass = disc(view, 0, 4, 4.34, aqua, 0.68)
	local fluid = disc(view, -0.13, 3.7, 4.15, lime, 0.61)
	local scan = disc(view, 0, 0.07, 4.5, lime)
	local beam = box(parent, 160, 265, 280, 3, white)
	beam.ZIndex = 4
	beam.BackgroundTransparency = 0.24
	local halo = box(beam, 0, -6, 280, 15, lime)
	halo.BackgroundTransparency = 0.61
	local core = new("Part", view, { Anchored = true, Size = Vector3.one * 1.22, Color = lime })
	local glow = core:Clone()
	glow.Size = Vector3.one * 1.43
	glow.Transparency = 0.64
	glow.Parent = view
	local bubbles = {}
	for i = 1, 22 do
		local r = 0.055 + i % 4 * 0.033
		bubbles[i] = new(
			"Part",
			view,
			{ Shape = Enum.PartType.Ball, Size = Vector3.one * r, Color = white, Transparency = 0.38, Anchored = true }
		)
	end
	local start = os.clock()
	local function update()
		local t = os.clock() - start
		core.CFrame = CFrame.new(0, 0.24 * math.sin(t * 5), 0) * CFrame.Angles(0.45, t * 3, 0.35)
		glow.CFrame = core.CFrame
		scan.Position = Vector3.new(0, 1.94 * math.sin(t * 5), 0)
		beam.Position = UDim2.fromOffset(160, 265 - 64 * scan.Position.Y)
		for i, b in bubbles do
			b.Position = Vector3.new(
				1.66 * math.cos(i * 8 + t),
				(i * 0.77 + t * (1.4 + i % 3)) % 4 - 2,
				1.02 * math.sin(i * 8 + t)
			)
		end
	end
	return view,
		update,
		function(color)
			core.Transparency = 1
			glow.Transparency = 1
			scan.Color = color
			halo.BackgroundColor3 = color
			glass.Color = color
			fluid.Color = color
		end,
		function()
			glass.Transparency = 1
			fluid.Transparency = 1
			scan.Transparency = 1
			beam:Destroy()
			for _, b in bubbles do
				b.Transparency = 1
			end
			for _, part in lid:GetChildren() do
				K.tween(part, { Position = part.Position + Vector3.yAxis * 2, Transparency = 1 }, 0.22)
			end
		end
end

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
	for i = 1, 32 do
		local a = i * math.pi / 16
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
	local skip = not settings.Effects
	local action = K.button(stage, "Skip", 210, 465, 180, 47, K.blue, function()
		skip = true
	end)
	action.ZIndex = 6
	local function focus(button)
		if game:GetService("UserInputService").GamepadEnabled then
			GS.SelectedObject = button
		end
	end
	focus(action)
	local function specimen(id, mutation)
		local vp = render(stage, id, mutation, 138, 139, 324, 224, 1.06)
		vp.Visible = false
		vp.ImageColor3 = Color3.new()
		vp.ZIndex = 3
		return vp
	end
	local prize = specimen(pet.id, pet.mutation)
	local mutation = pet.mutation ~= 1 and C.mutations[pet.mutation]
	local accent = mutation and mutation.color or rarity.color
	local power = math.min(C.petRarity(pet)/7,1)
	if not skip then
		local tank, update, tint, release = chamber(stage)
		local function waitFor(seconds)
			local finish = os.clock() + seconds
			repeat
				if skip or not layer.Parent then
					return false
				end
				update()
				Run.RenderStepped:Wait()
			until os.clock() >= finish
			return true
		end
		title.Text = string.upper(rarity.name)
		title.TextColor3 = rarity.color:Lerp(white, 0.18)
		status.Text = "Scanning DNA..."
		play(.84,"lock",.45)
		local portraits = {}
		local previous
		local pool = candidates or {pet.id}
		local portrait = require(script.Parent.Portrait)
		for i = 1, 10 do
			if skip or not layer.Parent then break end
			local slot = math.random(#pool)
			if slot==previous and #pool>1 then slot=slot%#pool+1 end
			previous=slot
			if not portraits[slot] then
				local icon=portrait(stage,pool[slot])
				icon.Position=UDim2.fromOffset(138,139)
				icon.Size=UDim2.fromOffset(324,224)
				icon.ImageColor3=Color3.fromRGB(9,15,35)
				icon.ZIndex=3
				portraits[slot]=icon
			end
			portraits[slot].Visible=true
			tint(aqua:Lerp(rarity.color, i / 10))
			play(.75 + i*.105,"tick",.25)
			if i==6 or i==9 then play(.85+i*.06,"bass",.26) end
			waitFor(.085 + .0027 * i * i)
			portraits[slot].Visible=false
		end
		for _,icon in portraits do icon:Destroy() end
		if not layer.Parent then return end
		if not skip then
			status.Text = "DNA locked!"
			play(1.2,"lock",.55)
			prize.Visible = true
			prize.ImageColor3 = Color3.fromRGB(18,22,44)
			K.tween(tank,{ImageColor3=rarity.color:Lerp(white,.42)},.15)
			waitFor(.21)
		end
		if not layer.Parent then return end
		release()
		K.tween(tank, { ImageTransparency = 1 }, 0.33)
		if not skip then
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
	prize.ImageColor3 = white
	prize.Visible = true
	if not skip then
		prize.ImageColor3 = rarity.color:Lerp(white,.44)
		K.tween(prize,{ImageColor3=white},.25)
		local scale = new("UIScale", prize, { Scale = 0.52 })
		game:GetService("TweenService")
			:Create(scale, TweenInfo.new(0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
			:Play()
	end
	if skip then play(1.6,"ping",.34) end
	local name = K.mutantName(label(stage, C.petName(pet), 10, 368, 580, 52, 41),pet.mutation)
	name.ZIndex = 5
	if not skip then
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
	label(stage, "$" .. K.num(C.income(pet)) .. "/s", 0, 419, 600, 34, 28, K.green).ZIndex = 5
	action:Destroy()
	local ok = K.button(stage, "Continue", guided and 213 or 115, 465, 174, 47, K.green, function()
		done(false)
	end)
	if not guided then K.button(stage, "View pets", 311, 465, 174, 47, K.blue, function()
		done(true)
	end) end
	focus(ok)
end
