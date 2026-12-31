local RS = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local UIS = game:GetService("UserInputService")
local GS = game:GetService("GuiService")
local Run = game:GetService("RunService")
local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui")
local shared = RS:WaitForChild("Shared")
local C = require(shared:WaitForChild("Config"))
local Layout = require(shared:WaitForChild("Layout"))
local Models = require(shared:WaitForChild("Models"))
local offlineRewards = require(script.Parent:WaitForChild("Offline"))
local dailyRewards = require(script.Parent:WaitForChild("Daily"))
local mutantIndex = require(script.Parent:WaitForChild("Index"))
local trailShop = require(script.Parent:WaitForChild("TrailShop"))
local K = require(script.Parent:WaitForChild("Kit"))
local remote = RS:WaitForChild("Action")
local new, box, label, button, num = K.new, K.box, K.label, K.button, K.num
local screen = new(
	"ScreenGui",
	gui,
	{ Name = "Splice", ResetOnSpawn = false, DisplayOrder = 5, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }
)
local hud = box(screen, 0, 0, 0, 0, K.ink)
hud.BackgroundTransparency = 1
local scale = new("UIScale", hud, {})
local function pin(f, x, y)
	f.AnchorPoint = Vector2.new(x, y)
	f.Position = UDim2.new(x, f.Position.X.Offset, y, f.Position.Y.Offset)
	return f
end
local function resize()
	local s = screen.AbsoluteSize
	local factor = math.max(0.1, math.min(s.X / 740, s.Y / 545, 1.55))
	scale.Scale = factor
	hud.Size = UDim2.fromOffset(s.X / factor, s.Y / factor)
end
screen:GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)
resize()
local data
local active
local selected = {}
local search = ""
local sort = "Income"
local open, close, notify
local settings = { Music = true, Sound = true, Shake = true, Effects = true }
local music = new("Sound", screen, {
	Name = "PocketMischief",
	SoundId = "rbxassetid://85514638232177",
	Volume = 0.3,
	Looped = true,
})
music:Play()
local chaseMusic = new("Sound", screen, {
	Name = "GuardianRush",
	SoundId = "rbxassetid://101057129340375",
	Volume = 0.34,
	Looped = true,
})
local chasing
local function startRush()
	if chasing and chaseMusic.IsLoaded then
		music:Pause()
		if settings.Music then chaseMusic:Play() end
	end
end
chaseMusic.Loaded:Connect(startRush)
local securedSound = new("Sound", screen, {
	Name = "DNASecured",
	SoundId = "rbxassetid://136497282489147",
	Volume = 0.46,
})
local cues = {}
for name, file in { tick="volume_slider.ogg", ping="electronicpingshort.wav", lock="switch.wav", bass="bass.wav" } do
	cues[name] = new("Sound",screen,{Name=name,SoundId="rbxasset://sounds/"..file})
end
task.spawn(function()
	game:GetService("ContentProvider"):PreloadAsync({ music, chaseMusic, securedSound, cues.tick, cues.ping, cues.lock, cues.bass })
end)
local function play(speed, cue, volume)
	if not settings.Sound then
		return
	end
	local sound = cues[cue or "tick"]
	if sound.IsPlaying then
		sound = sound:Clone()
		sound.Parent = screen
		game:GetService("Debris"):AddItem(sound, 4)
	end
	sound.Volume = volume or 0.36
	sound.PlaybackSpeed = speed or 1
	sound:Play()
end
local dirty = false
local function send(...)
	dirty = true
	remote:FireServer(...)
	play(1.3)
end
if Run:IsStudio() then
	local panel = box(hud, 132, 10, 154, 108, K.panel, 3)
	panel.ZIndex = 3
	panel.Visible = false
	local toggle = button(hud, "Cheats", 12, 10, 108, 40, K.gold, function()
		panel.Visible = not panel.Visible
	end)
	toggle.Name = "Cheats"
	button(panel, "+25 Speed", 8, 8, 138, 42, K.blue, function()
		send("studioBoost", "speed")
	end)
	button(panel, "+$10M", 8, 58, 138, 42, K.green, function()
		send("studioBoost", "money")
	end)
end
local previews = {}
local function preview(parent, id, mutation, x, y, w, h)
	previews[parent] = { id, mutation, x, y, w, h }
end
local function renderPreview(parent, id, mutation, x, y, w, h, distance)
	local vp = new("ViewportFrame", parent, {
		Size = UDim2.fromOffset(w, h),
		Position = UDim2.fromOffset(x, y),
		BackgroundTransparency = 1,
		Ambient = Color3.fromRGB(187, 188, 210),
		LightDirection = Vector3.new(-1, -2, 1),
	})
	local model = Models.make(id, mutation or 1)
	local portrait = require(script.Parent.Portrait)(vp,id,mutation)
	portrait.Size=UDim2.fromScale(1,1)
	model.ChildAdded:Connect(function(child)
		if child.Name ~= "Sculpt" then return end
		local ready = true
		game:GetService("ContentProvider"):PreloadAsync(child:GetChildren(), function(_, status)
			if status ~= Enum.AssetFetchStatus.Success then ready = false end
		end)
		if ready and child.Parent then portrait:Destroy() end
	end)
	model:GetAttributeChangedSignal("RetrySculptAt"):Connect(function()
		local retry=model:GetAttribute("RetrySculptAt")
		if not retry then return end
		task.delay(math.max(0,retry-os.clock())+.1,function()
			if model:IsDescendantOf(game) then require(shared.Sculpt)(model) end
		end)
	end)
	model.Parent = vp
	local cf, size = model:GetBoundingBox()
	local camera = new("Camera", vp, {
		FieldOfView = 34,
		CFrame = CFrame.lookAt(cf.Position + Vector3.new(-0.56, 0.38, -1).Unit * size.Magnitude * (distance or 1.8), cf.Position),
	})
	vp.CurrentCamera = camera
	local winged = id == 4 or id == 38 or id == 22 or id == 42 or id == 28 or id == 44
	local runner = id == 14 or id == 18 or id == 24 or id == 43
	local aquatic = id == 26 or id == 37
	local heavy = id == 17 or id == 29 or id == 41
	if heavy or distance or winged or runner or id == 36 or id == 2 or id == 3 or aquatic then
		-- The fallback rig can be much taller than its finished Blender mesh.
		local function frame(skin)
			if skin.Name ~= "Sculpt" then
				return
			end
			local cf, size = skin:GetBoundingBox()
			local direction = if id == 2 then Vector3.new(0.67, 0.09, -1).Unit
				elseif id == 3 then Vector3.new(0.49, 0.08, -1).Unit
				elseif id == 28 then Vector3.new(0.28, 0.06, -1).Unit
				elseif id == 44 then Vector3.new(-0.95, 0.09, -1).Unit
				elseif heavy then Vector3.new(1.65, 0.17, -1).Unit elseif winged then Vector3.new(0.78, 0.09, -1).Unit
				elseif runner then Vector3.new(2, 0.22, -1).Unit
				elseif aquatic then Vector3.new(1.88, 0.12, -1).Unit
				elseif id == 36 then Vector3.new(1.15, 0.12, -1).Unit else Vector3.new(-0.56, 0.28, -1).Unit
			local span = math.max(size.Y + 0.22 * size.Z, (size.X + 0.45 * size.Z) * h / w)
			if id == 3 then span *= 1.09 end
			if heavy or runner or aquatic then span = math.max(span, (size.Z * 0.9 + size.X * 0.45) * h / w) end
			camera.CFrame = CFrame.lookAt(cf.Position + direction * span * 1.82, cf.Position)
		end
		if model:FindFirstChild("Sculpt") then
			frame(model.Sculpt)
		else
			model.ChildAdded:Connect(frame)
		end
	end
	return vp
end
local top = pin(
	new("CanvasGroup", hud, {
		Name = "Location",
		Size = UDim2.fromOffset(320, 47),
		Position = UDim2.fromOffset(0, 7),
		BackgroundTransparency = 1,
		Visible = false,
	}),
	0.5,
	0
)
local panel = box(top, 5, 4, 310, 39, K.panel, 3)
local status = label(panel, "", 6, 2, 298, 35, 23)
local recommendation = label(panel, "", 6, 35, 298, 24, 18)
local popScale = new("UIScale", top, {})
local previousZone, entered
local lighting = game:GetService("Lighting")
local daylight = {
	FogColor = lighting.FogColor,
	OutdoorAmbient = lighting.OutdoorAmbient,
	ExposureCompensation = lighting.ExposureCompensation,
}
-- Only the local player changes light when crossing a biome boundary.
local rgb = Color3.fromRGB
local biomes = {
	[2] = { FogColor = rgb(246, 197, 139), OutdoorAmbient = rgb(154, 139, 147), ExposureCompensation = -0.26 },
	[3] = { FogColor = rgb(174, 215, 255), OutdoorAmbient = rgb(119, 145, 187), ExposureCompensation = -0.32 },
	[4] = { FogColor = rgb(172, 92, 110), OutdoorAmbient = rgb(163, 112, 136), ExposureCompensation = -0.27 },
	[5] = { FogColor = rgb(139, 207, 156), OutdoorAmbient = rgb(113, 156, 146), ExposureCompensation = -0.24 },
}
local function graphics()
	return script.Parent:GetAttribute("Graphics") or 3
end
local function lightZone(z)
	local bloom = lighting:FindFirstChild("Highlights")
	if bloom then
		bloom.Enabled = settings.Effects and graphics() > 1
	end
	K.tween(lighting, settings.Effects and biomes[z] or daylight, 0.8)
end
local function location(z)
	local now = os.clock()
	if previousZone ~= z then
		previousZone, entered = z, now
		lightZone(z)
		local biome = C.zones[z]
		status.Text = biome and biome.name or "Mutopia"
		status.TextColor3 = biome and biome.color or K.gold
		top.Size = UDim2.fromOffset(320, biome and 72 or 47)
		panel.Size = UDim2.fromOffset(310, biome and 64 or 39)
		recommendation.Visible = biome ~= nil
		recommendation.Text = biome and ("Recommended Speed: " .. num(biome.recommendedSpeed)) or ""
	end
	local t = now - entered
	top.Visible = t < 3.3 and not active
	if top.Visible then
		top.GroupTransparency = math.clamp(math.max(1 - t / 0.3, (t - 2.8) / 0.5), 0, 1)
		popScale.Scale = 1 - 0.08 * top.GroupTransparency
	end
end
local guide = pin(label(hud, "Loading laboratory...", 0, -142, 506, 38, 21), 0.5, 1)
guide.BackgroundColor3 = K.ink
guide.BackgroundTransparency = 0.16
new("UICorner", guide, { CornerRadius = UDim.new(0, 8) })
local counters = pin(box(hud, 10, -10, 208, 68, K.panel, 3), 0, 1)
if UIS.TouchEnabled then
	counters.AnchorPoint = Vector2.zero
	counters.Position = UDim2.fromOffset(14, 146)
end
local speed = label(counters, "", 5, 2, 198, 30, 23, K.blue)
local wallet = label(counters, "", 5, 32, 198, 32, 25, K.green)
local toast = pin(box(hud, 0, -84, 420, 47, K.ink, 3), 0.5, 1)
toast.ZIndex = 9
toast.Visible = false
local message = label(toast, "", 6, 3, 408, 41, 24, K.gold)
local version = 0
notify = function(text)
	version += 1
	local id = version
	message.Text = tostring(text)
	toast.Visible = true
	toast.Rotation = -2
	K.tween(toast, { Rotation = 0 })
	task.delay(2.5, function()
		if id == version then
			toast.Visible = false
		end
	end)
end
local blur = new("BlurEffect", lighting, { Size = 0 })
local window = pin(box(hud, 0, 0, 612, 438, K.panel, 5), 0.5, 0.5)
window.Visible = false
window.ZIndex = 6
local zoom = new("UIScale", window, {})
local head = box(window, 0, 0, 612, 58, K.blue, 3)
K.shine(head)
for i = 0, 23 do
	for j = 0, 1 do
		local stud = box(head, 10 + i * 25, 7 + j * 25, 15, 15, K.ink)
		stud.BackgroundTransparency = 0.9
	end
end
local title = label(head, "", 12, 3, 530, 52, 35)
local exit = button(head, "X", 557, 7, 45, 44, K.red, function()
	close()
end)
local scroll = new("ScrollingFrame", window, {
	Position = UDim2.fromOffset(9, 70),
	Size = UDim2.fromOffset(594, 356),
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	ScrollBarThickness = 7,
	ScrollingDirection = Enum.ScrollingDirection.Y,
	ScrollBarImageColor3 = K.blue,
})
local y = 0
local function row(color, height)
	local f = box(scroll, 6, y + 5, 570, height or 72, color or K.ink, 2)
	y += (height or 72) + 12
	return f
end
local function item(name, desc, cta, color, callback, mutation)
	local f = row()
	K.mutantName(label(f, name, 9, 4, 352, 33, 25), mutation)
	label(f, desc, 9, 37, 352, 29, 19, K.blue)
	if cta then
		button(f, cta, 370, 10, 190, 52, color, callback)
	end
	return f
end
local function tabs(names, callback)
	local w = 568 / #names
	for i, name in ipairs(names) do
		button(scroll, name, 6 + (i - 1) * w, y + 5, w - 9, 46, K.violet, function()
			callback(name)
		end)
	end
	y += 60
end
local function jump(name)
	if name == "Train" then close() send("train") return end
	open(name)
end
local sidebar = require(script.Parent:WaitForChild("Sidebar"))(hud, send, renderPreview)
local timers = {}
local pendingOffline
local revealLayer
close = function()
	if revealLayer then
		revealLayer:Destroy()
		revealLayer = nil
	end
	if pendingOffline then
		local showOffline = pendingOffline
		pendingOffline = nil
		showOffline()
		return
	end
	table.clear(timers)
	active = nil
	table.clear(previews)
	scroll:ClearAllChildren()
	GS.SelectedObject = nil
	K.tween(blur, { Size = 0 })
	K.tween(zoom, { Scale = 0.86 }, 0.1).Completed:Once(function()
		if not active then
			window.Visible = false
		end
	end)
end
local indexHeader = box(head, 0, 0, 640, 58, K.ink)
indexHeader.BackgroundTransparency = 1
K.icon(indexHeader, "Index").Position = UDim2.fromOffset(0, 2)
label(indexHeader, "Mutant Index", 70, 1, 240, 54, 36)
button(indexHeader, "Recipes", 368, 10, 116, 38, K.violet, function() jump("Recipes") end)
button(indexHeader, "Inventory", 499, 10, 132, 38, K.green, function() jump("Inventory") end)
local function show(name, draw)
	if sidebar.frame.Visible then sidebar.close() end
	if revealLayer then
		close()
	end
	local changed = active ~= name
	local pos = changed and Vector2.zero or scroll.CanvasPosition
	active = name
	table.clear(timers)
	table.clear(previews)
	scroll:ClearAllChildren()
	local index = name == "Index"
	indexHeader.Visible = index
	title.Text = index and "" or name
	local sprint = name == "Trails"
	window.Size = index and UDim2.fromOffset(710, 474) or sprint and UDim2.fromOffset(710, 382) or UDim2.fromOffset(612, 438)
	head.Size = UDim2.new(1, 0, 0, 58)
	exit.Position = UDim2.new(1, -32.5, 0, 29)
	scroll.Size = index and UDim2.fromOffset(692, 396) or sprint and UDim2.fromOffset(692, 304) or UDim2.fromOffset(594, 356)
	local banner = head:FindFirstChild("SprintHeader")
	if banner then banner.Visible = sprint end
	head.BackgroundColor3 = sprint and K.violet or name == "Daily" and K.gold or name == "Offline" and K.green or K.blue
	window.BackgroundColor3 = name == "Trails" and Color3.fromHex("7522cf") or K.panel
	y = 0
	draw()
	scroll.CanvasSize = UDim2.fromOffset(0, y + 5)
	scroll.CanvasPosition = pos
	window.Visible = true
	if changed then
		zoom.Scale = 0.83
		K.tween(zoom, { Scale = 1 })
		if settings.Effects then
			K.tween(blur, { Size = 12 })
		end
		play(1.6)
	end
	if UIS.GamepadEnabled and (not GS.SelectedObject or not GS.SelectedObject:IsDescendantOf(window)) then
		GS.SelectedObject = exit
	end
end
local function confirm(name, desc, cmd, arg, id, mutation)
	local back = active
	show("Confirm " .. name, function()
		if id then
			local f = row(K.violet, 140)
			preview(f, id, mutation, 0, 0, 570, 140)
		end
		local f = row(K.ink, 89)
		label(f, desc, 10, 5, 550, 79, 25)
		button(scroll, "Cancel", 10, y + 6, 266, 56, K.red, function()
			open(back)
		end)
		button(scroll, name, 294, y + 6, 276, 56, K.green, function()
			selected = {}
			close()
			send(cmd, arg)
		end)
		y += 72
	end)
end
local function petName(p)
	return C.petName(p) .. (p.stage > 1 and " / " .. C.stages[p.stage].name or "")
end
local function protected(p)
	return p.favorite or p.locked
end
local function inventory(mode)
	local pets, pick = {}, {}
	local total = 0
	for _, p in ipairs(data.pets) do
		if selected[p.uid] then
			table.insert(pick, p.uid)
			total += C.sell(p)
		end
		if string.find(string.lower(petName(p)), string.lower(search), 1, true) then
			table.insert(pets, p)
		end
	end
	table.sort(pets, function(a, b)
		if sort == "Rarity" and C.petRarity(a) ~= C.petRarity(b) then
			return C.petRarity(a) > C.petRarity(b)
		end
		if C.income(a) == C.income(b) then
			return a.uid < b.uid
		end
		return C.income(a) > C.income(b)
	end)
	local f = row(K.ink, 54)
	local input = new("TextBox", f, {
		BackgroundColor3 = K.panel,
		Position = UDim2.fromOffset(5, 5),
		Size = UDim2.fromOffset(352, 44),
		Text = search,
		TextColor3 = Color3.new(1, 1, 1),
		PlaceholderText = "Search mutants...",
		ClearTextOnFocus = false,
		TextSize = 22,
		Font = Enum.Font.FredokaOne,
	})
	input.FocusLost:Connect(function()
		if active == mode and search ~= input.Text then
			search = input.Text
			task.defer(open, mode)
		end
	end)
	button(f, "Sort • " .. sort, 371, 6, 190, 42, K.blue, function()
		sort = sort == "Income" and "Rarity" or "Income"
		open(mode)
	end)
	if mode == "Inventory" then
		if #pets > 0 then
			label(scroll, "Base odds per random specimen in its biome at 1× Luck", 6, y, 570, 24, 17, K.gold)
			y += 25
		end
		if #pets == 0 then
			item(search == "" and "No mutants yet" or "No matches", search == "" and "Clone DNA to get a mutant" or "Try another name")
		end
		for i, pet in pets do
			local rarity = C.rarities[C.petRarity(pet)]
			local col = (i - 1) % 3
			local card = box(scroll, 6 + col * 194, y + 5, 182, 220, rarity.color, 2)
			card.Name = "BagMutant"
			K.shine(card)
			previews[card] = { pet.id, pet.mutation, 32, 6, 118, 92, 1.4 }
			local star = button(card, "★", 6, 7, 36, 36, pet.favorite and K.gold or K.panel, function()
				send("favorite", pet.uid)
			end)
			star.Name = "Favorite"
			local lock = button(card, pet.locked and "🔒" or "🔓", 140, 7, 36, 36, pet.locked and K.gold or K.panel, function()
				send("lock", pet.uid)
			end)
			lock.Name = "Lock"
			star.ZIndex, lock.ZIndex = 2, 2
			K.mutantName(label(card, C.petName(pet), 4, 96, 174, 26, 22), pet.mutation)
			local odds = C.oddsLabel(pet)
			label(card, odds and rarity.name.." • "..odds or rarity.name, 4, 122, 174, 21, 17)
			local income = box(card, 8, 145, 166, 24, K.ink)
			label(income, "$" .. num(C.income(pet)) .. "/s", 0, 0, 166, 24, 20, K.green)
			button(card, pet.equipped and "Unequip" or "Equip", 9, 176, 164, 36, pet.equipped and K.red or K.green, function()
				send("equip", pet.uid)
			end)
			if col == 2 or i == #pets then
				y += 232
			end
		end
		return
	elseif mode == "Sell" then
		item(#pick .. " selected", "Locked and favorite mutants are safe", "Sell $" .. num(total), K.red, function()
			if #pick == 0 then
				notify("Select mutants first")
				return
			end
			confirm("Sell", "Permanently sell " .. #pick .. " mutants for $" .. num(total) .. "?", "sell", pick)
		end)
	elseif mode == "Fusion" then
		item(
			"Select three identical mutants",
			"Match species, rarity, stage and mutation",
			"Fuse " .. #pick .. "/3",
			K.green,
			function()
				if #pick ~= 3 then
					notify("Select exactly three mutants")
					return
				end
				local out
				for _, p in ipairs(data.pets) do
					if selected[p.uid] then
						if out and (C.petRarity(p) ~= C.petRarity(out) or p.id ~= out.id or p.stage ~= out.stage or p.mutation ~= out.mutation) then
							notify("Mismatched mutants")
							return
						end
						out = out or table.clone(p)
					end
				end
				if not C.stages[out.stage + 1] then
					notify("Already colossal!")
					return
				end
				out.stage += 1
				confirm(
					"Fuse",
					"Consume three for " .. petName(out) .. " • $" .. num(C.income(out)) .. "/s",
					"fusion",
					pick,
					out.id,
					out.mutation
				)
			end
		)
	else
		item("Crossbreed two mutants", "Both parents are consumed", "Cross " .. #pick .. "/2", K.green, function()
			if #pick ~= 2 then
				notify("Select exactly two parents")
				return
			end
			confirm(
				"Crossbreed",
				"Consume both selected parents if compatible? Stages reset. The stronger mutation is inherited.",
				"hybrid",
				pick
			)
		end)
		tabs({ "Recipes", "Inventory" }, jump)
	end
	if #pets == 0 then
		item("No matches", "Clone DNA to grow new mutants")
	end
	for _, p in ipairs(pets) do
		local rarity = C.rarities[C.petRarity(p)]
		local odds = C.oddsLabel(p)
		local card = row(rarity.color, 118)
		local gradient = K.shine(card)
		if C.petRarity(p) >= 7 and settings.Effects then
			game:GetService("TweenService")
				:Create(
					gradient,
					TweenInfo.new(4, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1),
					{ Rotation = 432 }
				)
				:Play()
		end
		preview(card, p.id, p.mutation, 0, 0, 125, 118)
		K.mutantName(label(card, petName(p), 125, 4, 432, 32, 24), p.mutation)
		label(
			card,
			rarity.name .. (odds and " • "..odds or "") .. "  •  $" .. num(C.income(p)) .. "/s  •  " .. num(p.size) .. "x",
			125,
			37,
			432,
			25,
			19
		)
		if protected(p) then
			label(card, "Protected", 125, 68, 433, 42, 23, K.gold)
		else
			button(
				card,
				selected[p.uid] and "Selected" or "Select",
				125,
				68,
				433,
				42,
				selected[p.uid] and K.green or K.blue,
				function()
					selected[p.uid] = not selected[p.uid]
					open(mode)
				end
			)
		end
	end
end
local function timer(f, finish)
	local l = label(f, "", 370, 10, 190, 52, 25, K.gold)
	timers[l] = finish
end
open = function(name)
	if not data then
		return
	end
	if name == "Active" or name == "DNA" or name == "Clone" then
		if active then
			close()
			if active then return end
		end
		sidebar.show(data, name ~= "Active")
		return
	end
	local changed = name ~= active
	if changed then
		selected = {}
		search = ""
	end
	show(name, function()
		if name == "Shop" then
			tabs({ "Train", "Trails", "Leaders" }, jump)
			tabs({ "Clone", "Fusion", "Hybrid", "Sell" }, jump)
			item(
				"Rebirth " .. (data.rebirths + 1),
				"Permanent bonus",
				"$" .. num(C.rebirthCost(data.rebirths)),
				K.gold,
				function()
					confirm(
						"Rebirth",
						"Reset money, speed and treadmill? Keep pets and gain +50% permanent earnings.",
						"rebirth"
					)
				end
			)
			for _, pass in ipairs(C.passes) do
				item(
					pass.name,
					pass.id > 0 and "Game pass" or "Unavailable",
					pass.id > 0 and "View" or nil,
					K.green,
					function()
						game:GetService("MarketplaceService"):PromptGamePassPurchase(player, pass.id)
					end
				)
			end
		elseif name == "Trails" then
			title.Text = "Trail Shop"
			trailShop(scroll, data, send, changed, head)
		elseif name == "Index" then
			mutantIndex(scroll, data, selected, renderPreview)
			if data.rookie == 10 then send("collection") end
		elseif name == "Recipes" then
			tabs({ "Hybrid", "Index" }, jump)
			for _, r in ipairs(C.recipes) do
				local known = data.seen[tostring(r.result)]
				local f = item(
					known and C.creatures[r.result].name or "Secret hybrid",
					C.creatures[r.a].name .. " + " .. C.creatures[r.b].name
				)
				if known then
					preview(f, r.result, 1, 365, 0, 195, 72)
				end
			end
		elseif name == "Daily" then
			title.Text = "Daily Rewards"
			dailyRewards(scroll, data, send, timers)
		elseif name == "Events" then
			timer(item(data.event ~= "" and data.event or "Next event", "Server event"), data.eventEnd)
			tabs({ "Leaders", "Daily", "Index" }, jump)
		elseif name == "Settings" then
			for _, key in {"Graphics", "Environment"} do
				local f = row(nil, 66)
				label(f, key .. " Quality", 6, 5, 225, 56, 21)
				for i, tier in {"Low", "Medium", "High"} do
					local selectedTier = script.Parent:GetAttribute(key) == i
					button(f, tier, 234 + (i-1)*111, 10, 102, 46, selectedTier and K.green or K.violet, function()
						if selectedTier then return end
						script.Parent:SetAttribute(key, i)
						if key == "Graphics" then
							lightZone(previousZone)
							blur.Size = settings.Effects and (i-1)*6 or 0
						end
						remote:FireServer(key, i)
						open(name)
					end)
				end
			end
			for _, key in ipairs({ "Music", "Sound", "Shake", "Effects" }) do
				item(
					key,
					"This session",
					settings[key] and "On" or "Off",
					settings[key] and K.green or K.red,
					function()
						settings[key] = not settings[key]
						script.Parent:SetAttribute(key, settings[key])
						if key == "Music" then
							local track = if chasing and chaseMusic.IsLoaded then chaseMusic else music
							if settings.Music then track:Resume() else track:Pause() end
						elseif key == "Effects" then
							lightZone(previousZone)
							blur.Size = settings.Effects and (graphics()-1)*6 or 0
						end
						open(name)
					end
				)
			end
		elseif name == "Leaders" then
			local ranks = {}
			for _, pl in ipairs(Players:GetPlayers()) do
				local stats = pl:FindFirstChild("leaderstats")
				if
					stats
					and stats:FindFirstChild("Rebirths")
					and stats:FindFirstChild("Money")
					and stats:FindFirstChild("Speed")
				then
					table.insert(ranks, { pl.Name, stats.Money.Value, stats.Speed.Value, stats.Rebirths.Value })
				end
			end
			table.sort(ranks, function(a, b)
				return a[2] > b[2]
			end)
			for i, r in ipairs(ranks) do
				item(
					i .. ". " .. r[1],
					"$" .. num(r[2]) .. " • Speed " .. num(r[3]) .. " • " .. r[4] .. " rebirths"
				)
			end
		else
			inventory(name)
		end
	end)
end
local hints = {
	Shop = "Upgrades, trails and rebirths",
	Index = "See discoveries and recipes",
	Slow = "Toggle precise movement",
	DNA = "Grow a mutant from bottled DNA",
	Creatures = "View active mutants",
	Inventory = "Equip or unequip mutants",
	Daily = "Claim your login bonus",
	Events = "Check the server event timer",
	Settings = "Adjust sound and effects",
}
local tooltip = box(hud, 0, 0, 268, 43, K.panel, 3)
tooltip.Visible = false
tooltip.ZIndex = 5
local hint = label(tooltip, "", 5, 2, 258, 39, 19)
local buttons = {}
local slow
for i, name in ipairs({ "Shop", "Index", "Slow", "DNA", "Creatures", "Inventory", "Daily", "Events", "Settings" }) do
	local left = i <= 3
	local color = ({ K.green, K.violet, K.blue, K.blue, K.violet, K.green, K.gold, K.red, K.blue })[i]
	local b, l = button(hud, name, 0, 0, 72, 69, color, function()
		if active then
			close()
			return
		end
		if name == "Slow" then
			send("slow")
		else
			open(name == "Creatures" and "Active" or name)
		end
	end)
	b.Name = name
	if i >= 7 then
		b.Position = UDim2.new(1, -48 - (9 - i) * 80, 0, 30)
	elseif left and UIS.TouchEnabled then
		b.Position = UDim2.fromOffset(48 + (i - 1) * 80, 98)
	else
		b.Position = UDim2.new(left and 0 or 1, left and 48 or -48, 0.5, (left and i - 2 or i - 5) * 79 - 18)
	end
	l.Text = name
	l.Size = UDim2.fromOffset(74, 22)
	l.Position = UDim2.fromOffset(-1, 46)
	l.ZIndex = 2
	K.icon(b, name)
	buttons[name] = b
	local function help()
		if active or UIS.TouchEnabled then
			return
		end
		tooltip.Position = UDim2.new(left and 0 or 1, left and 98 or -366, b.Position.Y.Scale, b.Position.Y.Offset - 22)
		hint.Text = hints[name]
		tooltip.Visible = true
	end
	local function hide()
		tooltip.Visible = false
	end
	b.MouseEnter:Connect(help)
	b.SelectionGained:Connect(help)
	b.SelectionLost:Connect(hide)
	b.MouseLeave:Connect(hide)
	b.Activated:Connect(hide)
	if name == "Slow" then
		slow = l
	end
end
local dock = pin(box(hud, 0, -10, 107, 57, K.ink, 3), 0.5, 1)
button(dock, "Lab", 6, 6, 95, 45, K.blue, function()
	send("home")
end)
local near, extracting
local siphon = require(script.Parent.Siphon)(hud, player, settings, play)
local prompt
local badge = new("Frame", screen, {
	Name = "SpecimenHold", Size = UDim2.fromOffset(182, 52), BackgroundTransparency = 1,
	AnchorPoint = Vector2.new(.5,.5), Visible = false, ZIndex = 4,
})
local function showSpecimen(node)
	if node then
		local point, visible = workspace.CurrentCamera:WorldToViewportPoint(node.Position)
		local side = if point.X > screen.AbsoluteSize.X*.65 then -1 else 1
		badge.Position = UDim2.fromOffset(point.X + side*138, point.Y)
		if not visible then node = nil end
	end
	if prompt and prompt.Parent == node and node then return end
	if prompt then
		prompt:Destroy()
		badge.Visible = false
		badge:ClearAllChildren()
		prompt = nil
	end
	if not node then return end
	local hold = new("ProximityPrompt", node, {
		Name = "ExtractDNA",
		Style = Enum.ProximityPromptStyle.Custom,
		ActionText = "Extract DNA",
		ObjectText = node:GetAttribute("Title") or "Specimen",
		KeyboardKeyCode = Enum.KeyCode.E,
		GamepadKeyCode = Enum.KeyCode.ButtonR2,
		ClickablePrompt = true,
		HoldDuration = 0.4,
		MaxActivationDistance = C.range,
		RequiresLineOfSight = false,
	})
	prompt = hold
	local card = box(badge, 4, 4, 174, 44, K.panel, 3)
	local text = label(card, "", 4, 2, 166, 32, 20)
	local fill = box(card, 7, 34, 0, 5, K.green)
	local hit = new("TextButton", badge, {
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", Selectable = false,
	})
	local progress = game:GetService("TweenService"):Create(fill, TweenInfo.new(hold.HoldDuration, Enum.EasingStyle.Linear),
		{Size = UDim2.fromOffset(160, 5)})
	hold.PromptShown:Connect(function(input)
		text.Text = if input == Enum.ProximityPromptInputType.Touch then "Hold to extract"
			elseif input == Enum.ProximityPromptInputType.Gamepad then "Hold RT • Extract" else "Hold E • Extract"
		if prompt == hold then badge.Visible = true end
	end)
	hold.PromptHidden:Connect(function() if prompt == hold then badge.Visible = false end end)
	hold.PromptButtonHoldBegan:Connect(function() progress:Play() end)
	hold.PromptButtonHoldEnded:Connect(function()
		progress:Cancel()
		fill.Size = UDim2.fromOffset(0, 5)
	end)
	hit.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
			hold:InputHoldBegin()
			local release
			release = input:GetPropertyChangedSignal("UserInputState"):Connect(function()
				if input.UserInputState ~= Enum.UserInputState.End and input.UserInputState ~= Enum.UserInputState.Cancel then return end
				release:Disconnect()
				if hold.Parent then hold:InputHoldEnd() end
			end)
		end
	end)
	hold.Triggered:Connect(function()
		if prompt == hold and near == node and node:GetAttribute("Available") and not node:GetAttribute("Collecting")
			and not (active or sidebar.frame.Visible or extracting or chasing or revealLayer) then
			send("start", node)
		end
	end)
end
UIS.InputBegan:Connect(function(input, handled)
	if extracting or (revealLayer and revealLayer:GetAttribute("FirstScan")) then return end
	if sidebar.frame.Visible and input.KeyCode == Enum.KeyCode.ButtonB then
		sidebar.close()
		return
	end
	if active and input.KeyCode == Enum.KeyCode.ButtonB then
		close()
		return
	end
	if handled then
		return
	end
	if input.KeyCode == Enum.KeyCode.ButtonY then
		if active then
			close()
		else
			GS.SelectedObject = if data and data.rookie and data.rookie > 0 then buttons.Settings else buttons.Shop
		end
	end
end)
local research, animateGuide = require(script.Parent.Research)(hud,send,renderPreview,buttons.DNA,buttons.Index,sidebar.frame,play)
local tutorials = {
	"Find fossils, pods and DNA echoes in Grasslands",
	"Hold the prompt near a specimen",
	"Run back to the safe plaza!",
	"Open DNA and choose a sample",
	"Your mutant is growing!",
}
local function shake()
	if settings.Shake and workspace.CurrentCamera then
		workspace.CurrentCamera.CFrame *= CFrame.Angles(math.random(-6, 6) * 0.001, math.random(-6, 6) * 0.001, 0)
	end
end
local last = 0
Run.RenderStepped:Connect(function()
	if not data then
		return
	end
	animateGuide()
	siphon.tick()
	if os.clock() - last < 0.12 then
		return
	end
	last = os.clock()
	if active then
		for card, args in pairs(previews) do
			local offset = card.AbsolutePosition.Y - scroll.AbsolutePosition.Y
			if
				offset >= -card.AbsoluteSize.Y
				and offset <= scroll.AbsoluteSize.Y
				and not card:FindFirstChildOfClass("ViewportFrame")
			then
				renderPreview(card, table.unpack(args))
			elseif active == "Discovery" and settings.Effects then
				local frame = card:FindFirstChildOfClass("ViewportFrame")
				local model = frame and frame:FindFirstChildOfClass("Model")
				if model then
					Models.animate(model, "celebrate", last)
				end
			elseif math.abs(offset) > scroll.AbsoluteSize.Y * 2 then
				local vp = card:FindFirstChildOfClass("ViewportFrame")
				if vp then
					vp:Destroy()
				end
			end
		end
	end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	local guided = data.rookie and data.rookie > 0
	local z = root and Layout.zone(root.Position) or 0
	near = false
	if z > 0 and not chasing and not require(shared.FieldCycle).phase(workspace:GetServerTimeNow()) then
		local distance = C.range
		for _, m in game:GetService("CollectionService"):GetTagged("Specimen") do
			local owner = m:GetAttribute("Researcher")
			if guided and (data.rookie ~= 6 or owner ~= player.UserId) or owner and owner ~= player.UserId then continue end
			if m:GetAttribute("Zone") ~= z or not m:GetAttribute("Available") or m:GetAttribute("Collecting") then continue end
			local gap = (m.Position - root.Position).Magnitude
			if gap <= distance then near, distance = m, gap end
		end
	end
	do
		local visible = not revealLayer and not extracting and (not UIS.TouchEnabled or not active)
		counters.Visible = visible
		if sidebar.frame.Visible then sidebar.tick() end
		for name, button in buttons do
			button.Visible = visible and (not guided or name=="Settings" or data.rookie==9 and name=="DNA" or data.rookie==10 and name=="Index") and (not sidebar.frame.Visible or name ~= "DNA" and name ~= "Creatures" and name ~= "Inventory")
		end
	end
	local blocked = sidebar.frame.Visible or extracting or chasing or active or revealLayer
	showSpecimen(if near and not blocked then near else nil)
	dock.Visible = not guided and not blocked
	if root and z >= 0 then
		location(z)
	else
		top.Visible = false
	end
	guide.Text = root and root:GetAttribute("Training") and (UIS.TouchEnabled and "Jump to leave the treadmill" or "Jump to leave • Space / A")
		or chasing and root and "RUN!  Safe zone • " .. math.ceil(math.max(0, -root.Position.Z)) .. " studs"
		or (z == 1 and data.tutorial == 1 and tutorials[2])
		or tutorials[data.tutorial]
		or ""
	guide.Visible = guide.Text ~= "" and not extracting and not active
	if guided then
		top.Visible = false
		guide.Visible = false
	end
	local secured = hud:FindFirstChild("EscapeReward")
	if secured then
		top.Visible=false
		if active or sidebar.frame.Visible or extracting then secured:Destroy() end
	end
	research(data,root,near,extracting,chasing,active or secured,sidebar.frame.Visible)
	if not guided and hud.Research.Visible then top.Visible=false end
	guide.TextColor3 = chasing and K.red or Color3.new(1, 1, 1)
	for l, finish in pairs(timers) do
		local s = math.max(0, finish - math.floor(workspace:GetServerTimeNow()))
		if active == "Daily" and s == 0 then open("Daily") break end
		l.Text = string.format("%02d:%02d:%02d", math.floor(s / 3600), math.floor(s / 60) % 60, s % 60)
	end
end)
local function pop(text, color)
	if not settings.Effects then
		return
	end
	local l = pin(label(hud, text, 0, 70, 320, 46, 32, color), 0.5, 0.5)
	K.tween(l, { Position = UDim2.fromScale(0.5, 0.44), TextTransparency = 1 }, 1)
	K.tween(l.UIStroke, { Transparency = 1 }, 1)
	game:GetService("Debris"):AddItem(l, 1)
end

local function burst(color, count)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root or not settings.Effects then
		return
	end
	local fx = new("ParticleEmitter", root, {
		Rate = 0,
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(color),
		LightEmission = 0.65,
		Lifetime = NumberRange.new(0.35, 0.85),
		Size = NumberSequence.new(0.8, 0),
		Speed = NumberRange.new(6, 14),
		SpreadAngle = Vector2.new(125, 125),
	})
	fx:Emit(count or 24)
	game:GetService("Debris"):AddItem(fx, 1)
end
local cloneReveal = require(script.Parent:WaitForChild("CloneReveal"))
local cloneQueue = {}
local presenting = false
local function queueClone(pet, fresh, candidates)
	table.insert(cloneQueue, {pet, fresh, candidates})
	if presenting then return end
	presenting = true
	while #cloneQueue > 0 and screen.Parent do
		while chasing or extracting or active do
			task.wait(.1)
		end
		if sidebar.frame.Visible then sidebar.close() end
		window.Visible = false
		active = "CloneReveal"
		if settings.Effects then K.tween(blur, {Size = (graphics()-1)*5}) end
		local layer = box(hud, 0, 0, 0, 0, K.ink)
		layer.Size = UDim2.fromScale(1, 1)
		layer.BackgroundTransparency = .38
		layer.ZIndex = 8
		layer.Active = true
		revealLayer = layer
		local entry = table.remove(cloneQueue, 1)
		local ok, err = pcall(cloneReveal, layer, entry[1], entry[2], renderPreview, play, settings, function(view)
			if revealLayer ~= layer then return end
			close()
			if view and data.rookie ~= 10 then open("Inventory") end
		end, data.rookie == 10 or data.rookie == 9, entry[3])
		if not ok then
			warn("Clone reveal", err)
			if revealLayer == layer then close() end
			notify("Cloned " .. petName(entry[1]))
		end
		while layer.Parent do task.wait(.1) end
	end
	presenting = false
end
remote.OnClientEvent:Connect(function(cmd, a, b, source, candidates)
	if cmd == "balance" and data then
		data.money = a
		wallet.Text = "$" .. num(a) .. "  +$" .. num(data.rate) .. "/s"
		return
	end
	if cmd == "state" then
		local old = data
		data = a
		wallet.Text = "$" .. num(a.money) .. "  +$" .. num(a.rate) .. "/s"
		speed.Text = "SPEED  " .. num(C.speed(a))
		slow.Text = a.slow and "Slow ON" or "Slow"
		if not old then
			for _, key in {"Graphics", "Environment"} do
				script.Parent:SetAttribute(key, a[key] or 3)
			end
			lightZone(previousZone)
			screen:SetAttribute("Ready", true)
		end
		if old and sidebar.frame.Visible and (dirty or old.credits ~= a.credits or old.rate ~= a.rate or old.slots ~= a.slots
			or old.chambers ~= a.chambers or #old.dna ~= #a.dna or #old.jobs ~= #a.jobs or #old.pets ~= #a.pets) then
			sidebar.show(data, sidebar.cloning)
		elseif active and old and (dirty or old.daily ~= a.daily or #old.pets ~= #a.pets or #old.jobs ~= #a.jobs or old.event ~= a.event) then
			if not revealLayer and not string.match(active, "^Confirm") and active ~= "Discovery" and active ~= "Offline" then
				open(active)
			end
		end
		dirty = false
	elseif cmd == "open" then
		open(a)
	elseif cmd == "extract" then
		if sidebar.frame.Visible then sidebar.close() end
		extracting = a
		if a:GetAttribute("Slot") then a:SetAttribute("Collecting",true) end
		local zone = a:GetAttribute("Zone")
		if zone >= 1 and zone <= 5 then
			require(shared.Sculpt)(nil, 30 + zone)
		end
		siphon.start(a, b, source, candidates)
	elseif cmd == "chase" then
		if extracting and extracting:GetAttribute("Slot") then extracting:SetAttribute("Collecting",false) end
		chasing = a
		startRush()
		extracting = nil
		siphon.finish(b)
		if b >= 10 then shake() end
		if active then
			close()
		end
	elseif cmd == "clear" then
		if extracting and extracting:GetAttribute("Slot") then extracting:SetAttribute("Collecting",false) end
		if chasing then
			chaseMusic:Stop()
			if settings.Music then music:Resume() end
		end
		chasing = nil
		extracting = nil
		siphon.clear()
	elseif cmd == "secured" then
		if settings.Effects then shake() end
		if settings.Sound then securedSound:Play() end
		require(script.Parent.EscapeReward)(hud,a,settings.Effects,buttons.DNA)
	elseif cmd == "impact" then
		burst(K.red)
		shake()
		play(0.38)
		pop("DNA dropped!", K.red)
	elseif cmd == "toast" then
		if string.find(a, "Escaped", 1, true) or string.find(a, "upgraded", 1, true) then
			burst(K.green)
		end
		notify(a)
		play(1.15)
	elseif cmd == "gain" then
		pop("+" .. num(a) .. " Speed", K.blue)
	elseif cmd == "offline" then
		local function offline()
			show("Offline", function()
				title.Text = "Welcome back!"
				offlineRewards(scroll, a, b, close)
			end)
		end
		if active == "Daily" then
			pendingOffline = offline
		else
			offline()
		end
	elseif cmd == "reveal" then
		if source == "clone" then
			queueClone(a, b, candidates)
			return
		end
		burst(C.rarities[C.petRarity(a)].color)
		play(1.9)
		show("Discovery", function()
			title.Text = b and "New discovery!" or "Mutant revealed!"
			local f = row(C.rarities[C.petRarity(a)].color, 235)
			K.shine(f)
			preview(f, a.id, a.mutation, 0, 0, 570, 235)
			item(petName(a), "$" .. num(C.income(a)) .. "/s", "View pets", K.green, function()
				open("Inventory")
			end, a.mutation)
		end)
	end
end)
require(script.Parent.FieldClock)(hud,remote)
remote:FireServer("ready")
