-- Run on a disposable Studio server. Isolate the module's private slot map.
local lab = game.ServerScriptService.Lab
local module = lab.Hunt:Clone()
module.Parent = lab
local H = require(module)
local E = require(lab.Economy)
local cycle = require(game.ReplicatedStorage.Shared.FieldCycle)
local tags = game:GetService("CollectionService")
local original = {}
for _,part in tags:GetTagged("Specimen") do original[part]=true end
H.build()
local nodes = {}
for _,part in tags:GetTagged("Specimen") do
	if not original[part] then nodes[part:GetAttribute("Slot")] = part end
end
assert(#nodes == 100)
local function session()
	local p = {data=E.defaults(),send=function() end}
	p.data.rookie = 0
	return p
end
local a,b = session(),session()
local first = H.stock(a,0)
local second = H.stock(b,0)
assert(first ~= second and first.ranks ~= second.ranks)
for i=1,17 do
	local part = nodes[i]
	local root = {Position=part.Position,CFrame=CFrame.new()}
	H.start(a,root,1,part)
	H.start(b,root,1,part)
	assert(a.guardian and b.guardian)
	H.clear(b)
	H.step(a,root,5.1,.1)
	assert(a.guardian.model and first.ranks[i]==0 and second.ranks[i]>0)
	H.clear(a)
	H.start(a,root,7,part)
	assert(not a.guardian)
end
assert(H.stock(a,0)==first and first.ranks[18]>0)
local root = {Position=nodes[18].Position,CFrame=CFrame.new()}
H.start(a,root,1,nodes[18])
H.step(a,root,5.1,.1)
root.Position = Vector3.zAxis
H.step(a,root,cycle.day,.1)
assert(not a.guardian and #a.data.dna==0)
root.Position=nodes[19].Position
H.start(a,root,cycle.day,nodes[19])
assert(not a.guardian)
local nextDay=H.stock(a,1)
assert(nextDay~=first and #nextDay.ranks==100 and not table.find(nextDay.ranks,0))
assert(H.stock(a,1)==nextDay)
for _,part in nodes do part:Destroy() end
module:Destroy()
return "Two independent stocks, dusk loss, closure and 100 replenished slots passed"
