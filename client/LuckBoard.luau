local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local tags = game:GetService("CollectionService")

local function face(part, side, player, send)
	local gui = K.new("SurfaceGui", player.PlayerGui, {
		Name = "LuckyGenes", Adornee = part, Face = side, LightInfluence = 0,
		SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = Vector2.new(650, 400),
		MaxDistance = 80, Active = true, ResetOnSpawn = false,
	})
	part.Destroying:Once(function() gui:Destroy() end)
	local header = K.box(gui, 10, 10, 630, 76, K.green, 2)
	K.shine(header)
	K.label(header, "☘  Lucky Genes", 12, 5, 370, 64, 49)
	local level = K.label(header, "", 390, 9, 224, 56, 36, K.gold)
	local odds = K.label(gui, "", 10, 91, 630, 64, 47)
	local choices = {}
	for i, bundle in C.luckBundles do
		local row = i > 4
		local width = row and 198 or 145
		local x = 17 + (row and i - 5 or i - 1) * (width + 12)
		local b = K.button(gui, "", x, row and 278 or 166, width, 99, K.blue, function()
			send("luck", bundle)
		end)
		b.Name = "Buy" .. bundle
		local title = K.label(b, "", 0, 3, width, 47, 36)
		local cost = K.label(b, "", 2, 50, width - 4, 42, 30, K.gold)
		choices[i] = { b, title, cost }
	end
	return function(data)
		local n = data.luckLevel
		level.Text = "Level " .. n
		odds.Text = string.format("%.2fx  →  %.2fx", 1 + n / 10, 1 + math.min(n + 1, C.luckCap) / 10)
		for i, bundle in C.luckBundles do
			local count, price = C.luckQuote(n, data.money, bundle)
			local max = bundle == "Max"
			local valid = count > 0 and (max or count == bundle)
			local b, title, cost = table.unpack(choices[i])
			b.Interactable = valid and price <= data.money
			b.BackgroundColor3 = not b.Interactable and K.panel or max and K.violet or i == 1 and K.green or K.blue
			title.Text = max and ("Max +" .. count) or ("+" .. bundle)
			cost.Text = valid and "$" .. K.num(price) or n == C.luckCap and "MAXED" or max and "$0" or "—"
		end
	end
end

return function(player, send)
	local faces, latest = {}, nil
	local function attach(part)
		if part:GetAttribute("Owner") ~= player.UserId then
			for _, side in { Enum.NormalId.Back, Enum.NormalId.Front } do
				local gui = K.new("SurfaceGui", part, { Face = side, LightInfluence = 0 })
				K.label(gui, "☘ Lucky Genes", 10, 80, 780, 440, 100, K.green)
			end
			return
		end
		table.clear(faces)
		for _, side in { Enum.NormalId.Back, Enum.NormalId.Front } do
			local update = face(part, side, player, send)
			table.insert(faces, update)
			if latest then update(latest) end
		end
	end
	tags:GetInstanceAddedSignal("LuckBoard"):Connect(attach)
	for _, part in tags:GetTagged("LuckBoard") do attach(part) end
	return function(data)
		latest = data
		for _, update in faces do update(data) end
	end
end
