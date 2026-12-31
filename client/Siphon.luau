local C = require(game.ReplicatedStorage.Shared.Config)
local K = require(script.Parent.Kit)
local capsule = require(script.Parent.Capsule)
local energy = require(script.Parent.SiphonFX)
local makeClover = require(script.Parent.LuckClover)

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
	local clover = makeClover(tag)
	local zone, rarity, base, previousTier
	local lastHit, lastOdds, lastTime, turn
	local folder, update, stream, node, start, seed, previous, flight, launch, final
	function ui.clear()
		if folder then folder:Destroy() end
		folder, flight, stream, node, update, final = nil,nil,nil,nil,nil,nil
		tag.Visible = false
	end
	function ui.start(part, timestamp, roll, rank)
		ui.clear()
		if not part then return end
		node, start, seed = part, timestamp, roll
		zone, rarity = part:GetAttribute("Zone"), rank or part:GetAttribute("Rarity")
		base = C.sampleLuck(0, seed, zone, rarity)
		previousTier, previous = C.luckTier(base), 1
		lastHit, lastOdds, lastTime, turn = -math.huge, nil, 0, 0
		dna.Text = C.rarities[rarity].name .. " DNA"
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
		local odds = final or C.sampleLuck(t, seed, zone, rarity)
		local displayed = math.round(odds * 100) / 100
		local tier = C.luckTier(displayed)
		local evolved = not flight and tier > previousTier
		-- Relative beats keep high starting rolls from maxing out the animation immediately.
		local gain = odds / base
		local step = math.floor(math.round(gain * 100) / 100)
		local milestone = evolved or (not flight and step > previous and t - lastHit >= 0.16)
		if milestone then
			lastHit = t
			play(math.min(1.85, 0.76 + tier * 0.055 + math.min(step, 8) * 0.07))
			if evolved then play(1.45 + tier * 0.055) end
		end
		local pulse = settings.Effects and math.max(0, 1 - (t - lastHit) / 0.22)^2 or 0
		local growth = 1 - 0.72^(step - 1) * 0.96^(tier - 1)
		local size = 1 + 1.5 * growth
		turn += (t - lastTime) * (3 + 0.48 * (tier - 1) + 17 * (gain - 1) / (gain + 2))
		lastTime = t
		local tint = clover(tier, t, pulse, settings.Effects)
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
		if stream then stream(origin, center, tint, progress, t, milestone, flight ~= nil, size, turn, tier, evolved) end
		local point, visible = camera:WorldToScreenPoint(center + camera.CFrame.UpVector * (1.52 * size))
		tag.Visible = visible and not flight
		local w,h = hud.Size.X.Offset, hud.Size.Y.Offset
		local scale = hud.UIScale.Scale
		zoom.Scale = math.min((1 + 0.6 * growth) * (1 + pulse * 0.18), w / 270, h / 190)
		local margin = 130 * zoom.Scale
		tag.Position = UDim2.fromOffset(math.clamp(point.X/scale, margin, w-margin), math.clamp(point.Y/scale, 86*zoom.Scale, h-12))
		luck.TextColor3 = tint:Lerp(Color3.new(1,1,1), pulse * 0.85)
		if lastOdds ~= displayed then
			lastOdds = displayed
			luck.Text = (displayed >= 1000 and K.num(displayed) or string.format("%.2f", displayed)) .. "x Luck"
		end
		previous, previousTier = step, tier
	end
	return ui
end
