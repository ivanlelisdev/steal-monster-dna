-- One shared flat sprite sheet, baked by assets/hud_icons.py.
local sheet = game.ReplicatedStorage.Shared:WaitForChild("Static"):GetAttribute("HudAtlas")
local slots = {}
for i,key in {"Shop","Index","Slow","DNA","Creatures","Inventory","Daily","Events","Settings","Cash"} do
	slots[key] = Vector2.new((i-1)%5,math.floor((i-1)/5))*192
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
	icon.Image = sheet
	icon.Parent = parent
	return icon
end
