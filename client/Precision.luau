local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local UIS = game:GetService("UserInputService")
local tags = game:GetService("CollectionService")

return function(hud, player, send, settings)
	local panel = K.box(hud, 0, 0, 490, 164, K.ink, 4)
	panel.Name = "Precision"
	panel.Visible = false
	panel.AnchorPoint = Vector2.new(0.5, 1)
	panel.Position = UDim2.new(0.5, 0, 1, -16)
	local title = K.label(panel, "", 8, 3, 386, 36, 24)
	local clock = K.label(panel, "", 399, 4, 82, 34, 23, K.gold)
	local rail = K.box(panel, 15, 48, 460, 35, K.panel)
	local bands = {}
	for i, color in {K.green, K.blue, K.violet, K.gold} do
		bands[i] = K.box(rail, 0, 0, 0, 35, color)
		K.shine(bands[i])
	end
	local risk = K.label(bands[1], "", 0, 0, 160, 35, 18)
	local mark = K.box(rail, 0, -6, 8, 47, Color3.new(1,1,1), 3)
	mark.AnchorPoint = Vector2.new(0.5, 0)
	local detail = K.label(panel, "", 6, 87, 478, 28, 19, K.blue)
	local hint = K.label(panel, "", 8, 118, 474, 38, 24, K.gold)
	local zone, state, pending, drawnAt
	local function act(cmd)
		if not state or pending then return end
		local now = workspace:GetServerTimeNow()
		if now < state.start then return end
		pending = true
		send(cmd, drawnAt or now)
	end
	local push = K.button(panel, "Extract Again", 10, 102, 264, 52, K.violet, function() act("push") end)
	local run = K.button(panel, "Run!", 286, 102, 194, 52, K.green, function() act("run") end)
	local fx, target, oldFov
	local function connect()
		local character = player.Character
		local hand = character and (character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm"))
		if not hand or not settings.Effects then return end
		for _, g in tags:GetTagged("Guardian") do
			if g:GetAttribute("Zone") ~= zone or not g.PrimaryPart then continue end
			fx = K.new("Part", character, {
				Name = "Extractor", Size = Vector3.new(0.36,0.36,1.7), Color = K.blue,
				Material = Enum.Material.Neon, Massless = true, CanCollide = false, CanTouch = false,
				CanQuery = false, CFrame = hand.CFrame * CFrame.new(0,-0.2,-0.5),
			})
			K.new("WeldConstraint", fx, {Part0 = hand, Part1 = fx})
			for _, z in {-0.7, 0.7} do
				local collar = K.new("Part", fx, {
					Size = Vector3.new(0.52,0.52,0.29), Color = K.panel, Massless = true,
					CanCollide = false, CanTouch = false, CanQuery = false, CFrame = fx.CFrame * CFrame.new(0,0,z),
				})
				K.new("WeldConstraint", collar, {Part0 = fx, Part1 = collar})
			end
			local tip = K.new("Attachment", fx, {Position = Vector3.new(0,0,-0.85)})
			target = K.new("Attachment", g.PrimaryPart, {Position = Vector3.new(0,3,0)})
			K.new("Beam", fx, {
				Attachment0 = target, Attachment1 = tip, FaceCamera = true, Width0 = 0.65, Width1 = 0.23,
				Color = ColorSequence.new(K.green, K.blue), LightEmission = 1,
				Texture = "rbxasset://textures/particles/sparkles_main.dds", TextureSpeed = 3, TextureLength = 1.1,
			})
			K.new("Beam", fx, {
				Attachment0 = target, Attachment1 = tip, FaceCamera = true, Width0 = 0.15, Width1 = 0.08,
				Color = ColorSequence.new(K.blue), LightEmission = 1,
			})
			K.new("Highlight", fx, {Adornee = g, FillTransparency = 0.88, OutlineTransparency = 0.35,
				DepthMode = Enum.HighlightDepthMode.Occluded})
			break
		end
		local camera = workspace.CurrentCamera
		oldFov = camera.FieldOfView
		K.tween(camera, {FieldOfView = oldFov * 0.92})
	end
	local ui = {}
	function ui.show(z, a)
		zone, state, pending, drawnAt = z, a, false, nil
		if not panel.Visible then connect() end
		panel.Visible = true
		local choosing = a.choice == true
		push.Visible, run.Visible = choosing, choosing
		hint.Visible, detail.Visible, rail.Visible = not choosing, not choosing, not choosing
		local over = a.round > 0
		if fx then
			local tint = over and K.red or K.blue
			fx.Highlight.OutlineColor, fx.Highlight.FillColor = tint, tint
			fx.Highlight.FillTransparency = 0.92 - a.round * 0.08
			fx.Color = tint
		end
		if choosing then
			title.Text = a.quality .. "% DNA   •   Push your luck?"
			local top = C.cloneWeights(a.quality, z)[6]
			local base = C.cloneWeights(25, z)[6]
			hint.Visible = true
			hint.Position = UDim2.fromOffset(8, 47)
			hint.Text = string.format("%s  %.3f%%  •  %.1fx odds", C.rarities[z+5].name, top, top/base)
			push.TextLabel.Text = UIS.TouchEnabled and "Extract Again" or "Again  [E / RT]"
			run.TextLabel.Text = UIS.TouchEnabled and "Run!" or "Run  [Q / B]"
		else
			hint.Position = UDim2.fromOffset(8, 118)
			hint.Text = UIS.TouchEnabled and "Tap to stop on gold!" or "Click or press E / RT on gold!"
			local edges = {0, 0.35, 0.6, 0.9 + 0.02 * a.round, 1}
			for i, band in bands do
				band.Position = UDim2.fromScale(edges[i], 0)
				band.Size = UDim2.fromScale(edges[i+1] - edges[i], 1)
			end
			bands[1].BackgroundColor3 = over and K.red or K.green
			risk.Text = over and "-10% • RUN" or ""
			detail.Text = over and "Red forces escape  •  Gold adds 50% DNA" or "Gold guarantees a perfect 100% sample"
		end
	end
	function ui.input(input)
		if not state then return end
		local key = input.KeyCode
		local confirm = key == Enum.KeyCode.E or key == Enum.KeyCode.ButtonR2
		if state.choice then
			if confirm then act("push") elseif key == Enum.KeyCode.Q or key == Enum.KeyCode.ButtonB then act("run") end
		elseif confirm or input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			act("strike")
		end
	end
	function ui.tick()
		local elapsed = workspace:GetServerTimeNow() - state.start
		clock.Text = string.format("%.1fs", math.clamp(C.roundTime - elapsed, 0, C.roundTime))
		if state.choice or pending then return end
		drawnAt = state.start + elapsed
		local x = C.needle(zone, state.round, elapsed)
		mark.Position = UDim2.new(x, 0, 0, -6)
		local q = C.strike(state.quality, state.round, x)
		title.Text = (state.round == 0 and "Extract DNA" or "Overcharge " .. state.round) .. "   •   " .. q .. "%"
	end
	function ui.clear()
		state = nil
		panel.Visible = false
		if fx then fx:Destroy() fx = nil end
		if target then target:Destroy() target = nil end
		if oldFov then K.tween(workspace.CurrentCamera, {FieldOfView = oldFov}) oldFov = nil end
	end
	return ui
end
