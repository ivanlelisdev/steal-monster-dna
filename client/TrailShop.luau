local K = require(script.Parent.Kit)
local trails = require(game.ReplicatedStorage.Shared.Config).trails
local art = script.Parent:WaitForChild("TrailArt")
local hex = Color3.fromHex
local rims = { "b9faff", "62ff86", "52caff", "42eaff", "ff9881", "fff369", "caff26", "ff99ee", "e190ff", "b27bfc" }
local purple = Color3.fromHex("8425db")
local first = 4
local function picture(id)
	local size = id == "Header" and Vector2.new(640, 58) or Vector2.new(224, 196)
	local bytes = game:GetService("EncodingService")
		:Base64Decode(buffer.fromstring(art:WaitForChild(tostring(id)).Value))
	local image = assert(game:GetService("AssetService"):CreateEditableImage({ Size = size }), "Image budget exhausted")
	image:WritePixelsBuffer(Vector2.zero, size, bytes)
	return image
end

return function(parent, data, send, reset, head)
	if reset then
		first = 4
	end
	if not head:FindFirstChild("SprintHeader") then
		local ok, img = pcall(picture, "Header")
		if ok then
			K.new(
				"ImageLabel",
				head,
				{
					Name = "SprintHeader",
					ImageContent = Content.fromObject(img),
					Size = UDim2.fromOffset(640, 58),
					Position = UDim2.fromOffset(4, 0),
					BorderSizePixel = 0,
					ZIndex = 2,
				}
			)
		end
	end
	local tray = K.box(parent, 0, 0, 692, 303, hex("1b063f"), 2)
	local cards = K.box(tray, 74, 15, 544, 273, purple)
	cards.BackgroundTransparency = 1
	local function draw()
		cards:ClearAllChildren()
		for slot = 0, 2 do
			local id = first + slot
			local trail = trails[id]
			local card = K.box(cards, slot * 184, 0, 176, 273, hex(rims[id]), 2)
			card.UICorner.CornerRadius = UDim.new(0, 16)
			local field = K.box(card, 5, 5, 166, 263, id == 4 and hex("0050e8") or trail.color, 2)
			field.UICorner.CornerRadius = UDim.new(0, 12)
			local ok, image = pcall(picture, id)
			if ok then
				local icon = K.new("ImageLabel", field, {
					Name = trail.name,
					ImageContent = Content.fromObject(image),
					Position = UDim2.fromOffset(0, 32),
					Size = UDim2.fromOffset(166, 146),
					BorderSizePixel = 0,
				})
				icon.Destroying:Once(function()
					image:Destroy()
				end)
			else
				warn(image)
				K.label(field, trail.name, 4, 40, 160, 190, 26, trail.color)
			end
			K.label(field, trail.name, 2, 0, 162, 33, 29).UIStroke.Thickness = 3
			local badge = K.box(field, 7, 177, 152, 34, purple, 2)
			K.shine(badge)
			K.label(badge, K.num(trail.mult) .. "x Speed", 2, 1, 148, 31, 21)
			local wearing = data.trail == id
			local owned = data.trails[tostring(id)]
			K.button(
				field,
				wearing and "Unequip" or owned and "Equip" or "$" .. K.num(trail.price),
				8,
				218,
				150,
				40,
				wearing and K.red or K.green,
				function()
					send("trail", wearing and 0 or id)
				end
			)
		end
	end
	for _, dir in { -1, 1 } do
		K.button(tray, dir < 0 and "<" or ">", dir < 0 and 17 or 635, 121, 40, 61, purple, function()
			first = (first - 1 + dir) % (#trails - 2) + 1
			draw()
		end)
	end
	draw()
end
