-- Small baked previews share no EditableMesh budget with the live rigs.
local assets = game:GetService("AssetService")
local encoding = game:GetService("EncodingService")
local portraits = game.ReplicatedStorage.Shared.Portraits
local K = require(script.Parent.Kit)

return function(parent,id)
	local size = Vector2.new(192,192)
	local source = portraits:FindFirstChild(tostring(id))
	local image = source and assets:CreateEditableImage({Size=size})
	if not image then return K.icon(parent,"DNA") end
	local bytes = encoding:Base64Decode(buffer.fromstring(source.Value))
	image:WritePixelsBuffer(Vector2.zero,size,encoding:DecompressBuffer(bytes,Enum.CompressionAlgorithm.Zstd))
	local icon=K.new("ImageLabel",parent,{
		Name="Portrait", BackgroundTransparency=1, Size=UDim2.fromScale(1,1),
		ScaleType=Enum.ScaleType.Fit, ImageContent=Content.fromObject(image),
	})
	icon.Destroying:Once(function() image:Destroy() end)
	return icon
end
