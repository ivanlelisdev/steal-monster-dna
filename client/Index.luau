local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local box, label, hex = K.box, K.label, Color3.fromHex
local white = hex("FFFFFF")
local names = { "Grasslands", "Desert", "Tundra", "Volcano", "Wasteland" }

local function meter(parent, x, y, width, height, count, total, prefix)
	local bar = box(parent, x, y, width, height, K.ink, 2)
	if count > 0 then
		local fill = box(bar, 0, 0, width * count / total, height, K.green, 1)
		K.shine(fill)
	end
	label(bar, prefix .. count .. " / " .. total, 0, 0, width, height, 19)
end

local function art(parent, render, id, known, x, y, w, h)
	local preview = render(parent, id, 1, x, y, w, h, 1)
	-- The fallback rig can be much taller than its finished Blender mesh.
	local model = preview:FindFirstChildOfClass("Model")
	local function frame(skin)
		if skin.Name ~= "Sculpt" then
			return
		end
		local cf, size = skin:GetBoundingBox()
		local direction = Vector3.new(-0.56, 0.28, -1).Unit
		local span = math.max(size.Y + 0.22 * size.Z, (size.X + 0.45 * size.Z) * h / w)
		preview.CurrentCamera.CFrame = CFrame.lookAt(cf.Position + direction * span * 1.82, cf.Position)
	end
	if model:FindFirstChild("Sculpt") then
		frame(model.Sculpt)
	else
		model.ChildAdded:Connect(frame)
	end
	if not known then
		preview.ImageColor3 = hex("131022")
	end
end

return function(parent, data, state, render)
	local counts, total = {}, 0
	for z in C.zones do
		counts[z] = 0
		for id = z * 6 - 5, z * 6 do
			if data.seen[tostring(id)] then
				counts[z] += 1
				total += 1
			end
		end
	end
	local tabs = {}
	local page = box(parent, 0, 52, 692, 344, K.ink)
	page.BackgroundTransparency = 1
	local function show(z)
		page:ClearAllChildren()
		for i, b in tabs do
			b.BackgroundColor3 = if i == z then C.zones[i].color else hex("444566")
			b.UIStroke.Color = if i == z then white else K.ink
		end
		local cards = {}
		local info = box(page, 467, 4, 220, 330, hex("24223D"), 3)
		local detail = box(info, 0, 0, 220, 250, K.ink)
		detail.BackgroundTransparency = 1
		local function selectCard(id)
			state.species = id
			for key, card in cards do
				card.UIStroke.Color = if key == id then white else K.ink
			end
			detail:ClearAllChildren()
			local c = C.creatures[id]
			local known = data.seen[tostring(id)]
			local rarity = C.rarities[c.rarity]
			local scene = box(detail, 8, 8, 204, 134, if known then rarity.color else hex("9895B5"), 2)
			K.shine(scene)
			art(scene, render, id, known, 0, 0, 204, 134)
			label(detail, known and c.name or "???", 5, 145, 210, 30, 26)
		label(detail, rarity.name, 6, 175, 208, 22, 19, c.rarity == 8 and hex("DBBFFF") or rarity.color)
			label(
				detail,
				known and ("$" .. K.num(c.income) .. "/s base") or "Undiscovered",
				4,
				199,
				212,
				22,
				18,
				known and K.green or hex("C0BCE4")
			)
			label(detail, C.weights[(id - 1) % 6 + 1] .. "% at 25% DNA", 4, 223, 212, 21, 16, K.gold)
		end
		local complete = data.completed[tostring(z)]
		local reward = box(info, 8, 252, 204, 70, complete and hex("126649") or hex("39355A"), 2)
		K.icon(reward, "Daily").Position = UDim2.fromOffset(-4, 8)
		label(reward, complete and "Bonus earned" or "Find all 6", 62, 7, 137, 24, 18)
		label(reward, "+$" .. K.num(C.indexBonus(z)), 62, 31, 137, 32, 25, K.green)
		local first = z * 6 - 5
		for n = 0, 5 do
			local id = first + n
			local c = C.creatures[id]
			local rarity = C.rarities[c.rarity]
			local known = data.seen[tostring(id)]
			local card = K.button(
				page,
				"",
				6 + (n % 3) * 153,
				6 + math.floor(n / 3) * 144,
				140,
				131,
				c.rarity == 8 and hex("9270BD") or rarity.color,
				function()
					selectCard(id)
				end
			)
			card.Name = "Species" .. id
			cards[id] = card
			local shadow = box(card, 22, 87, 96, 12, K.ink)
			shadow.BackgroundTransparency = 0.7
			K.new("UICorner", shadow, { CornerRadius = UDim.new(1, 0) })
			art(card, render, id, known, 0, 18, 140, 87)
			label(card, known and c.name or "???", 3, 1, 134, 23, 18)
			local band = box(card, 5, 104, 130, 23, K.ink, 1)
			band.BackgroundTransparency = 0.24
			label(band, rarity.name, 0, 0, 130, 23, 16)
		end
		meter(page, 6, 294, 446, 38, total, 30, "Unlocked  ")
		selectCard(state.species or first)
	end
	for z, name in names do
		local tab, caption = K.button(
			parent,
			name .. "  " .. counts[z] .. "/6",
			6 + (z - 1) * 138,
			5,
			128,
			36,
			K.panel,
			function()
				state.species = nil
				show(z)
			end
		)
		caption.UITextSizeConstraint.MaxTextSize = 17
		tabs[z] = tab
	end
	show(state.species and C.creatures[state.species].zone or 1)
end
