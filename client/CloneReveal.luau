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

local function pop(parent, color)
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

return function(layer, pet, fresh, render, play, settings, done)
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
		-- Shuffle the other five biome shapes once. The real clone stays hidden until release.
		local pool = {}
		local first = (species.zone - 1) * 6 + 1
		for id = first, first + 5 do
			if id ~= pet.id then table.insert(pool, id) end
		end
		local shadows = {}
		for i = 1, 10 do
			if skip or not layer.Parent then break end
			local slot = (i - 1) % 5 + 1
			if not shadows[slot] then
				local id = table.remove(pool, math.random(#pool))
				shadows[slot] = specimen(id, 1)
			end
			local shadow = shadows[slot]
			shadow.Name = "Silhouette"
			shadow.Visible = true
			tint(aqua:Lerp(rarity.color, i / 10))
			play(0.76 + i * 0.1)
			waitFor(0.115 + 0.0038 * i * i)
			shadow.Visible = false
		end
		for _, shadow in shadows do shadow:Destroy() end
		if not layer.Parent then return end
		release()
		K.tween(tank, { ImageTransparency = 1 }, 0.33)
		if not skip then
			pop(stage, rarity.color)
		end
	end
	if not layer.Parent then
		return
	end
	title.Text = string.upper(rarity.name)
	title.TextColor3 = rarity.color:Lerp(white, 0.18)
	status.Text = (fresh and "NEW DISCOVERY!  •  " or "") .. (pet.mutation == 1 and "No mutation" or C.mutations[pet.mutation].tier .. " mutation")
	prize.AnchorPoint = Vector2.one * 0.5
	prize.Position = UDim2.fromOffset(300, 238)
	prize.Size = UDim2.fromOffset(444, 280)
	prize.ImageColor3 = white
	prize.Visible = true
	if not skip then
		local scale = new("UIScale", prize, { Scale = 0.48 })
		game:GetService("TweenService")
			:Create(scale, TweenInfo.new(0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
			:Play()
	end
	play(1.98)
	local prefix = pet.mutation == 1 and "" or C.mutations[pet.mutation].name .. " "
	label(stage, prefix .. species.name, 10, 368, 580, 52, 41).ZIndex = 5
	label(stage, "$" .. K.num(C.income(pet)) .. "/s", 0, 419, 600, 34, 28, K.green).ZIndex = 5
	action:Destroy()
	local ok = K.button(stage, "Continue", 115, 465, 174, 47, K.green, function()
		done(false)
	end)
	K.button(stage, "View pets", 311, 465, 174, 47, K.blue, function()
		done(true)
	end)
	focus(ok)
end
