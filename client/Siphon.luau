local C = require(game.ReplicatedStorage.Shared.Config)
local K = require(script.Parent.Kit)
local capsule = require(script.Parent.Capsule)
local energy = require(script.Parent.SiphonFX)
local palette = {
	Color3.new(1,1,1), K.green, K.blue, Color3.fromHex("C187FF"),
	K.gold, K.red, Color3.fromHex("FF79C9"),
}

return function(hud, player, settings, play)
	local ui = {}
	local tag = K.box(hud, 0, 0, 244, 80, K.ink)
	tag.BackgroundTransparency = 1
	tag.Name = "SiphonLuck"
	tag.AnchorPoint = Vector2.new(0.5,1)
	tag.Visible = false
	local zoom = K.new("UIScale", tag, {})
	local luck = K.label(tag, "", 40, 0, 204, 46, 100)
	luck.UIStroke.Thickness = 3
	local dna = K.label(tag, "", 0, 43, 244, 32, 24)
	local clover = K.box(tag, 1, 0, 42, 46, K.ink)
	clover.Name = "Clover"
	clover.BackgroundTransparency = 1
	local stem = K.box(clover, 20, 19, 4, 25, K.green, 2)
	stem.Rotation = -16
	-- Each heart points inward. Draw the shared outline behind the green faces.
	for _, pad in {2, 0} do
		for i = 0, 3 do
			local leaf = K.box(clover, 20, 18, 0, 0, K.ink)
			leaf.BackgroundTransparency = 1
			leaf.Rotation = i * 90
			local color = if pad > 0 then K.ink else Color3.fromHex(i < 2 and "86F52A" or "36D639")
			local tip = K.box(leaf, -5-pad, -13-pad, 10+2*pad, 10+2*pad, color)
			tip.Rotation = 45
			for _, x in {-9, -1} do
				local lobe = K.box(leaf, x-pad, -17-pad, 10+2*pad, 10+2*pad, color)
				K.new("UICorner", lobe, { CornerRadius = UDim.new(1, 0) })
			end
			if pad == 0 then
				local shine = K.box(leaf, -6, -15, 4, 2, Color3.fromHex("DEFF99"))
				shine.Rotation = -34
			end
		end
	end
	local lastHit, lastOdds, lastTime, turn
	local folder, update, stream, node, start, seed, previous, flight, launch, final
	function ui.clear()
		if folder then folder:Destroy() end
		folder, flight, stream, node, update, final = nil,nil,nil,nil,nil,nil
		tag.Visible = false
	end
	function ui.start(part, timestamp, roll)
		ui.clear()
		if not part then return end
		node, start, seed, previous = part, timestamp, roll, 1
		lastHit, lastOdds, lastTime, turn = -math.huge, nil, 0, 0
		dna.Text = C.rarities[node:GetAttribute("Rarity")].name .. " DNA"
		folder = K.new("Folder", workspace, {Name = "LocalSiphon"})
		update = capsule(folder)
		if settings.Effects then stream = energy(folder) end
	end
	function ui.finish(multiplier)
		if not folder then return end
		flight, final = workspace:GetServerTimeNow(), multiplier
		play(1.85)
	end
	function ui.tick()
		if not folder then return end
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		local camera = workspace.CurrentCamera
		if not root or not camera or not node or not node.Parent then ui.clear() return end
		local now = workspace:GetServerTimeNow()
		local t = math.max(0, now - start)
		local progress = math.min(t / C.siphonTime, 1)
		local odds = final or C.sampleLuck(math.min(t, C.siphonTime), seed)
		local displayed = math.round(odds * 100) / 100
		local step = math.floor(displayed)
		-- Give rapid rolls one burst per beat, without limiting the actual multiplier.
		local milestone = not flight and step > previous and t - lastHit >= 0.16
		if milestone then
			lastHit = t
			play(math.min(1.85, 0.85 + step * 0.13))
		end
		local pulse = settings.Effects and math.max(0, 1 - (t - lastHit) / 0.22)^2 or 0
		local growth = 1 - 0.72^(step - 1)
		local size = 1 + 1.5 * growth
		-- Integrate angular speed so a new multiplier never jumps the helix to a different angle.
		turn += (t - lastTime) * (3 + 17 * (odds - 1) / (odds + 2))
		lastTime = t
		local band = math.floor(progress * 8)
		local tint = band == 8 and Color3.fromHSV((t * 2.8) % 1, 0.74, 1) or palette[math.max(1,band)]
		local origin = node.Position
		local center = root.Position + (origin - root.Position)*0.16 + camera.CFrame.RightVector*(2.35 + 0.75 * growth)
			+ Vector3.yAxis*(1.15 + 0.14*math.sin(t*5))
		if flight then
			local u = math.min(1, (now-flight)/0.33)
			if u >= 1 then
				folder["DNA Capsule"]:Destroy()
				game:GetService("Debris"):AddItem(folder, 0.65)
				folder = nil
				ui.clear()
				return
			end
			center = (launch or center):Lerp(root.Position, u*u) + Vector3.yAxis * math.sin(u*math.pi)*0.6
			pulse = 1-u
		else
			launch = center
		end
		update(CFrame.new(center)*camera.CFrame.Rotation*CFrame.Angles(0,0,0.18*math.sin(t*3)), tint, progress, turn, pulse, size)
		if stream then stream(origin, center, tint, progress, t, milestone, flight ~= nil, size, turn) end
		local point, visible = camera:WorldToScreenPoint(center + camera.CFrame.UpVector * (1.52 * size))
		tag.Visible = visible and not flight
		local w,h = hud.Size.X.Offset, hud.Size.Y.Offset
		local scale = hud.UIScale.Scale
		zoom.Scale = math.min((1 + 0.6 * growth) * (1 + pulse * 0.18), w / 270, h / 190)
		local margin = 130 * zoom.Scale
		tag.Position = UDim2.fromOffset(math.clamp(point.X/scale, margin, w-margin), math.clamp(point.Y/scale, 86*zoom.Scale, h-12))
		clover.Rotation = -14 + pulse * 18
		luck.TextColor3 = tint:Lerp(Color3.new(1,1,1), pulse * 0.85)
		if lastOdds ~= displayed then
			lastOdds = displayed
			luck.Text = (displayed >= 1000 and K.num(displayed) or string.format("%.2f", displayed)) .. "x Luck"
		end
		previous = step
	end
	return ui
end
