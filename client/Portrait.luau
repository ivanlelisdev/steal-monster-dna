-- Small baked previews share no EditableMesh budget with the live rigs.
local assets = game:GetService("AssetService")
local encoding = game:GetService("EncodingService")
local portraits = game.ReplicatedStorage.Shared.Portraits
local K = require(script.Parent.Kit)

local shared = game.ReplicatedStorage.Shared
local looks = require(shared.MutationLook)
local config = require(shared.Config)

return function(parent,id,mutation)
	local size = Vector2.new(192,192)
	local source = portraits:FindFirstChild(tostring(id))
	local image = source and assets:CreateEditableImage({Size=size})
	if not image then return K.icon(parent,"DNA") end
	local bytes = encoding:Base64Decode(buffer.fromstring(source.Value))
	local pixels = encoding:DecompressBuffer(bytes,Enum.CompressionAlgorithm.Zstd)
	local paint = looks.palette(config.mutations[mutation or 1])
	image:WritePixelsBuffer(Vector2.zero,size,if paint then looks.pixels(pixels,192,192,paint) else pixels)
	local icon=K.new("ImageLabel",parent,{
		Name="Portrait", BackgroundTransparency=1, Size=UDim2.fromScale(1,1),
		ScaleType=Enum.ScaleType.Fit, ImageContent=Content.fromObject(image),
	})
	icon.Destroying:Once(function() image:Destroy() end)
	return icon
end
