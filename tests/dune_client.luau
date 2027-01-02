-- Run in Studio Play on the client, without touching saved inventory.
local shared = game.ReplicatedStorage.Shared
local M = require(shared.Models)
local player = game.Players.LocalPlayer
local portrait = require(player.PlayerScripts.Lab.Portrait)
local textures = require(shared.MutationTextures)
local gui = Instance.new("ScreenGui")
gui.Parent = player.PlayerGui
local subjects, items = {}, {}
local id = ... or 7
local atlas = if id==10 then "Emberwing" else "DunePup"
for i = 1, #require(shared.Config).mutations do
	local row = textures[i]
	if i ~= 1 and not row then continue end
	local icon = portrait(gui,id,i)
	-- Studio only marks a portrait loaded once it has been drawn.
	icon.Size = UDim2.fromOffset(8,8)
	assert(icon.ImageRectOffset == Vector2.new((id-6)*192,192))
	assert(icon.Image == (if row then "rbxassetid://"..row.Portrait0 else shared.Static:GetAttribute("Portrait0")))
	table.insert(items,icon)
	local p = M.make(id,i)
	p:ScaleTo(.35)
	p:PivotTo(CFrame.new(0,300+i*2,20))
	p.Parent = workspace
	table.insert(subjects,p)
	local s = assert(p:WaitForChild("Sculpt",5))
	assert(s.Head.TextureID == (if row then "rbxassetid://"..row[atlas] else shared.Static:GetAttribute(atlas)))
	table.insert(items,s.Head)
end
local failures = {}
game.ContentProvider:PreloadAsync(items,function(id,status)
	if status ~= Enum.AssetFetchStatus.Success then table.insert(failures,id) end
end)
local deadline = os.clock()+10
for _,icon in gui:GetChildren() do
	while not icon.IsLoaded and os.clock()<deadline do task.wait() end
	if not icon.IsLoaded then table.insert(failures,icon.Image) end
end
gui:Destroy()
for _,p in subjects do p:Destroy() end
assert(#failures == 0, table.concat(failures,","))
return #subjects.." "..atlas.." portrait and skin pairs loaded"
