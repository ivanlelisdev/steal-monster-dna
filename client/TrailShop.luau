local K = require(script.Parent.Kit)
local trails = require(game.ReplicatedStorage.Shared.Config).trails
local art = script.Parent:WaitForChild("TrailArt")
local size = Vector2.new(256, 224)
local purple = Color3.fromHex("8425db")
local first = 4
local function picture(id)
	local bytes = game:GetService("EncodingService")
		:Base64Decode(buffer.fromstring(art:WaitForChild(tostring(id)).Value))
	local image = assert(game:GetService("AssetService"):CreateEditableImage({ Size = size }), "Image budget exhausted")
	image:WritePixelsBuffer(Vector2.zero, size, bytes)
	return image
end

return function(parent, data, send, reset)
	if reset then
		first = 4
	end
	local tray = K.box(parent, 0, 0, 594, 351, Color3.fromHex("321158"), 2)
	local cards = K.box(tray, 29, 5, 536, 342, purple)
	cards.BackgroundTransparency = 1
	local function draw()
		cards:ClearAllChildren()
		for slot = 0, 2 do
			local id = first + slot
			local trail = trails[id]
			local card = K.box(cards, slot * 180 + 2, 2, 172, 335, purple, 3)
			card.UIStroke.Color = Color3.fromHex("bd73ff")
			local field = K.box(card, 2, 2, 168, 331, Color3.fromHex("240852"), 2)
			K.label(field, trail.name, 2, 1, 164, 38, 28)
			local ok, image = pcall(picture, id)
			if ok then
				local icon = K.new(
					"ImageLabel",
					field,
					{
						Name = trail.name,
						ImageContent = Content.fromObject(image),
						Position = UDim2.fromOffset(0, 40),
						Size = UDim2.fromOffset(168, 190),
						BorderSizePixel = 0,
					}
				)
				icon.Destroying:Once(function()
					image:Destroy()
				end)
			else
				warn(image)
				K.label(field, trail.name, 4, 40, 160, 190, 26, trail.color)
			end
			local badge = K.box(field, 8, 225, 152, 37, purple, 2)
			K.shine(badge)
			K.label(badge, K.num(trail.mult) .. "x Speed", 2, 1, 148, 34, 21)
			local wearing = data.trail == id
			local owned = data.trails[tostring(id)]
			K.button(
				field,
				wearing and "Unequip" or owned and "Equip" or "$" .. K.num(trail.price),
				9,
				271,
				150,
				51,
				wearing and K.red or K.green,
				function()
					send("trail", wearing and 0 or id)
				end
			)
		end
	end
	for _, dir in { -1, 1 } do
		K.button(tray, dir < 0 and "<" or ">", dir < 0 and 1 or 558, 145, 35, 59, purple, function()
			first = (first - 1 + dir) % (#trails - 2) + 1
			draw()
		end)
	end
	draw()
end
