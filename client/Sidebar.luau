local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local box, label, button = K.box, K.label, K.button
local GS = game:GetService("GuiService")
local UIS = game:GetService("UserInputService")

return function(hud, send, preview, open)
	local panel = box(hud, 0, 0, 338, 372, K.panel, 4)
	panel.Name = "LabSidebar"
	panel.AnchorPoint = Vector2.new(1, 0.5)
	panel.Position = UDim2.new(1, -12, 0.5, -38)
	panel.Visible = false
	panel.ZIndex = 5
	local header = box(panel, 0, 0, 338, 58, K.gold, 3)
	K.shine(header)
	for x = 8, 322, 22 do
		for y = 9, 34, 25 do
			box(header, x, y, 14, 14, K.ink).BackgroundTransparency = 0.91
		end
	end
	local title = label(header, "", 6, 6, 194, 46, 28)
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
	button(panel, ">", -51, 6, 43, 46, K.red, sidebar.close)
	local upgrade, price = button(header, "", 204, 9, 124, 40, K.green, function()
		send(sidebar.cloning and "chamber" or "slot")
	end)
	local switch, tab = button(panel, "", 10, 317, 90, 44, K.violet, function()
		open(sidebar.cloning and "Active" or "Clone")
	end)
	local _, view = button(panel, "View All", 110, 317, 90, 44, K.blue, function()
		open("Creatures")
	end)
	local _, caption = button(panel, "", 210, 317, 118, 44, K.green, function()
		if sidebar.cloning then
			open("Base")
		else
			send("best")
		end
	end)
	for _, text in { tab, view, caption } do
		text:FindFirstChildOfClass("UITextSizeConstraint").MaxTextSize = 19
	end
	function sidebar.tick()
		-- EditableMesh memory is shared with the world and clone reveal.
		if not sidebar.cloning then
			for _, card in list:GetChildren() do
				local top = card.AbsolutePosition.Y - list.AbsolutePosition.Y
				local viewport = card:FindFirstChildOfClass("ViewportFrame")
				local center = top + card.AbsoluteSize.Y / 2
				if center >= 0 and center < list.AbsoluteWindowSize.Y then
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
		local cost = if cloning then C.chambers[data.chambers + 1] else C.slots[data.slots + 1]
		upgrade.Visible = cost ~= nil
		price.Text = cost and "+1  $" .. K.num(cost) or ""
		title.Size = UDim2.fromOffset(cost and 194 or 326, 46)
		header.BackgroundColor3 = cloning and K.blue or K.gold
		tab.Text = cloning and "Active" or "Cloning"
		caption.Text = cloning and "Upgrade Lab" or "Equip Best"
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
				label(card, zone.name, 58, 6, 146, 27, 19)
				label(card, d.percent .. "% DNA", 58, 34, 146, 26, 18)
				if growing then
					local pill = box(card, 210, 13, 90, 42, K.ink, 2)
					clocks[label(pill, "", 0, 0, 90, 42, 24, K.gold)] = d.finish
				elseif #data.jobs < data.chambers then
					button(card, "Clone", 210, 13, 90, 42, K.green, function()
						send("clone", d.uid)
					end)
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
				local creature = C.creatures[pet.id]
				local card = row(C.rarities[creature.rarity].color)
				card:SetAttribute("DNA", pet.id)
				card:SetAttribute("Mutation", pet.mutation)
				label(card, creature.name, 75, 6, 130, 27, 20)
				label(card, "$" .. K.num(C.income(pet)) .. "/s", 75, 34, 130, 27, 20, K.green)
				button(card, "Unequip", 211, 13, 90, 42, K.red, function()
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
				cloning and "Extract DNA from a guardian" or "Choose a mutant from View All",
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
			GS.SelectedObject = switch
		end
	end
	return sidebar
end
