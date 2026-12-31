local shared = game.ReplicatedStorage.Shared
local library = shared:WaitForChild("Static")
local textures = require(shared.MutationTextures)
local K = require(script.Parent.Kit)

return function(parent,id,mutation)
	local page = "Portrait"..math.floor((id-1)/25)
	local slot = (id-1)%25
	local row = textures[mutation or 1]
	local image = if row then "rbxassetid://"..row[page] else library:GetAttribute(page)
	if not image then return K.icon(parent,"DNA") end
	return K.new("ImageLabel",parent,{
		Name="Portrait", BackgroundTransparency=1, Size=UDim2.fromScale(1,1),
		ScaleType=Enum.ScaleType.Fit, Image=image,
		ImageRectSize=Vector2.new(192,192), ImageRectOffset=Vector2.new(slot%5,math.floor(slot/5))*192,
	})
end
