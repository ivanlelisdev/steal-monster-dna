local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local box, label, button = K.box, K.label, K.button
local GS = game:GetService("GuiService")
local UIS = game:GetService("UserInputService")

return function(hud, send, preview)
	local panel = box(hud, 0, 0, 338, 372, K.panel, 4)
	panel.Name = "LabSidebar"
	panel.AnchorPoint = Vector2.new(1, 0.5)
	panel.Position = UDim2.new(1, -12, 0.5, 0)
	panel.Visible = false
	panel.ZIndex = 5
	local header = box(panel, 0, 0, 338, 58, K.gold, 3)
	K.shine(header)
	for x = 8, 322, 22 do
		for y = 9, 34, 25 do
			box(header, x, y, 14, 14, K.ink).BackgroundTransparency = 0.91
		end
	end
	local title = label(header, "", 6, 6, 326, 46, 28)
	local list = K.new("ScrollingFrame", panel, {
		Position = UDim2.fromOffset(6, 66),
		Size = UDim2.fromOffset(326, 242),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		ScrollBarThickness = 5,
		ScrollBarImageColor3 = K.blue,
		ScrollingDirection = Enum.ScrollingDirection.Y,
	})
	local sidebar = { frame = panel }
	local clocks = {}
	function sidebar.close()
		if GS.SelectedObject and GS.SelectedObject:IsDescendantOf(panel) then
			GS.SelectedObject = nil
		end
		panel.Visible = false
		list:ClearAllChildren()
		table.clear(clocks)
	end
	local collapse = button(panel, ">", -51, 6, 43, 46, K.red, sidebar.close)
	local best = button(panel, "Equip Best", 11, 317, 316, 44, K.green, function()
		send("best")
	end)
	local market = game:GetService("MarketplaceService")
	local buy, price = button(panel, "Instant Clone • Coming Soon", 11, 317, 316, 44, K.violet, function()
		if not sidebar.forSale then return end
		market:PromptProductPurchase(game.Players.LocalPlayer, C.instantProduct)
	end)
	buy.Visible = false
	buy.Selectable, buy.Interactable = false, false
	price.TextSize = 19
	if C.instantProduct > 0 then
		task.spawn(function()
			local ok, info = pcall(market.GetProductInfoAsync, market, C.instantProduct, Enum.InfoType.Product)
			if ok and info.IsForSale and info.PriceInRobux then
				price.Text = "1 instant clone • R$" .. info.PriceInRobux
				sidebar.forSale = true
				buy.Selectable, buy.Interactable = true, true
			end
		end)
	end
	function sidebar.tick()
		-- EditableMesh memory is shared with the world and clone reveal.
		if not sidebar.cloning then
			for _, card in list:GetChildren() do
				local top = card.AbsolutePosition.Y - list.AbsolutePosition.Y
				local viewport = card:FindFirstChildOfClass("ViewportFrame")
				local center = top + card.AbsoluteSize.Y / 2
				if card:GetAttribute("DNA") and center >= 0 and center < list.AbsoluteWindowSize.Y then
					if not viewport then
						preview(card, card:GetAttribute("DNA"), card:GetAttribute("Mutation"), 0, 0, 76, 68, 1.5)
					end
				elseif viewport then
					viewport:Destroy()
				end
			end
			return
		end
		local now = workspace:GetServerTimeNow()
		for text, finish in clocks do
			local left = math.max(0, math.ceil(finish - now))
			text.Text = left == 0 and "Ready!" or string.format("%d:%02d", math.floor(left / 60), left % 60)
		end
	end
	function sidebar.show(data, cloning)
		local changed = not panel.Visible or sidebar.cloning ~= cloning
		local pos = changed and Vector2.zero or list.CanvasPosition
		sidebar.cloning = cloning
		list:ClearAllChildren()
		table.clear(clocks)
		best.Visible = not cloning
		buy.Visible = cloning and (data.credits or 0)==0 and (not sidebar.forSale or #data.dna>0)
		panel.Size = UDim2.fromOffset(338, cloning and not buy.Visible and 318 or 372)
		header.BackgroundColor3 = cloning and K.blue or K.gold
		local y = 4
		local function row(color)
			local card = box(list, 5, y, 309, 68, color, 2)
			K.shine(card)
			y += 79
			return card
		end
		if cloning then
			title.Text = #data.jobs .. "/" .. data.chambers .. " Cloning"
			local function sample(d, growing)
				local zone = C.zones[d.zone]
				local card = row(zone.color)
				local icon = K.icon(card, "DNA")
				icon.Position = UDim2.fromOffset(-6, 6)
				local name = zone.name .. (not growing and (data.credits or 0)>0 and not d.rookie and " • Timed" or " DNA")
				label(card, name, 58, 6, 146, 27, 19)
				local text = d.rarity and (C.rarities[d.rarity].name .. " • " .. K.num(d.luck) .. "x") or d.percent .. "% DNA"
				label(card, text, 55, 34, 152, 26, 18)
				if growing then
					local pill = box(card, 210, 13, 90, 42, K.ink, 2)
					clocks[label(pill, "", 0, 0, 90, 42, 24, K.gold)] = d.finish
				elseif #data.jobs < data.chambers then
					local selectDNA = K.new("TextButton", card, {
						Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1),
					})
					if d.rookie then selectDNA.Name = "FreeClone" end
					selectDNA.Activated:Connect(function()
						send("clone", d.uid)
					end)
					if not d.rookie and (data.credits or 0)>0 then
						selectDNA.Size = UDim2.fromOffset(205,68)
						button(card,"Instant ×"..data.credits,208,12,94,43,K.green,function() send("instant",d.uid) end)
					else
						label(card, d.rookie and "FREE" or "Select", 210, 13, 90, 42, 21)
					end
				else
					label(card, "Full", 210, 13, 90, 42, 21)
				end
			end
			for _, job in data.jobs do
				sample(job, true)
			end
			for _, dna in data.dna do
				sample(dna, false)
			end
			sidebar.tick()
		else
			local count = 0
			for _, pet in data.pets do
				if not pet.equipped then
					continue
				end
				count += 1
				local card = row(C.rarities[C.petRarity(pet)].color)
				card:SetAttribute("DNA", pet.id)
				card:SetAttribute("Mutation", pet.mutation)
				K.mutantName(label(card, C.petName(pet), 73, 1, 125, 25, 21), pet.mutation)
				local odds = C.oddsLabel(pet)
				label(card, "$" .. K.num(C.income(pet)) .. "/s", 73, 26, 125, 21, 19, K.green)
				if odds then label(card, odds, 73, 47, 125, 18, 16, K.gold) end
				button(card, "Unequip", 202, 12, 99, 44, K.red, function()
					send("equip", pet.uid)
				end)
			end
			title.Text = count .. "/" .. data.slots .. " Active"
		end
		if y == 4 then
			local icon = K.icon(list, cloning and "DNA" or "Creatures")
			icon.Position = UDim2.fromOffset(112, 41)
			icon.Size = UDim2.fromOffset(100, 76)
			label(list, cloning and "No bottled DNA" or "No active mutants", 5, 121, 309, 32, 24)
			label(
				list,
				cloning and "Collect a fossil, pod or echo" or "Choose a mutant from Inventory",
				5,
				157,
				309,
				26,
				18,
				K.blue
			)
			y = 192
		end
		list.CanvasSize = UDim2.fromOffset(0, y)
		list.CanvasPosition = pos
		panel.Visible = true
		if UIS.GamepadEnabled and (changed or not GS.SelectedObject or not GS.SelectedObject:IsDescendantOf(panel)) then
			GS.SelectedObject = cloning and collapse or best
		end
	end
	return sidebar
end
