-- One shared flat sprite sheet, baked by assets/hud_icons.py.
local encoding = game:GetService("EncodingService")
local source = script.Parent:WaitForChild("HudAtlas")
local size = Vector2.new(960,384)
local sheet = game:GetService("AssetService"):CreateEditableImage({Size=size})
local slots = {}
for i,key in {"Shop","Index","Slow","DNA","Creatures","Inventory","Daily","Events","Settings","Cash"} do
	slots[key] = Vector2.new((i-1)%5,math.floor((i-1)/5))*192
end
if sheet then
	local bytes = encoding:Base64Decode(buffer.fromstring(source.Value))
	sheet:WritePixelsBuffer(Vector2.zero,size,encoding:DecompressBuffer(bytes,Enum.CompressionAlgorithm.Zstd))
end
return function(parent,key)
	local icon = Instance.new("ImageLabel")
	icon.Name = key.."Icon"
	icon.BackgroundTransparency = 1
	icon.Size = UDim2.fromOffset(72,51)
	icon.Position = UDim2.fromOffset(0,-3)
	icon.ScaleType = Enum.ScaleType.Fit
	icon.ImageRectSize = Vector2.new(192,192)
	icon.ImageRectOffset = assert(slots[key],key)
	if sheet then icon.ImageContent = Content.fromObject(sheet) end
	icon.Parent = parent
	return icon
end
