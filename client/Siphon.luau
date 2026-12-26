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
	local luck = K.label(tag, "", 40, 0, 204, 46, 36)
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
	local lastPercent
	local folder, update, stream, node, start, seed, previous, flight, launch, final
	function ui.clear()
		if folder then folder:Destroy() end
		folder, flight, stream, node, update, final = nil,nil,nil,nil,nil,nil
		tag.Visible = false
	end
	function ui.start(part, timestamp, roll)
		ui.clear()
		if not part then return end
		node, start, seed, previous, lastPercent = part, timestamp, roll, 0, -1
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
		local q = math.floor(math.min(t / C.siphonTime, 1) * 200)
		local progress = q / 200
		local step = math.floor(q / 25)
		local milestone = step > previous
		if milestone and not flight then play(0.78 + step * 0.12) end
		local tint = step == 8 and Color3.fromHSV((t * 2.8) % 1, 0.74, 1) or palette[math.max(1,step)]
		local origin = node.Position
		local center = root.Position + (origin - root.Position)*0.16 + camera.CFrame.RightVector*2.35
			+ Vector3.yAxis*(1.15 + 0.14*math.sin(t*5))
		local pulse = settings.Effects and math.max(0, 1 - (q % 25)/9) or 0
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
		update(CFrame.new(center)*camera.CFrame.Rotation*CFrame.Angles(0,0,0.18*math.sin(t*3)), tint, progress, t, pulse)
		if stream then stream(origin, center, tint, progress, t, milestone, flight ~= nil) end
		local point, visible = camera:WorldToScreenPoint(center + Vector3.yAxis*1.42)
		tag.Visible = visible and not flight
		local w,h = hud.Size.X.Offset, hud.Size.Y.Offset
		local scale = hud.UIScale.Scale
		tag.Position = UDim2.fromOffset(math.clamp(point.X/scale,135,w-135), math.clamp(point.Y/scale,92,h-12))
		zoom.Scale = 0.93 + progress*0.1 + pulse*0.12
		clover.Rotation = -14 + pulse * 8
		luck.TextColor3 = tint
		if lastPercent ~= q then
			lastPercent = q
			local odds = final or C.sampleLuck(math.min(t, C.siphonTime), seed)
			luck.Text = (odds >= 1000 and K.num(odds) or string.format("%.2f", odds)) .. "x Luck"
		end
		previous = step
	end
	return ui
end
