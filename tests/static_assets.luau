local rb = require("@lune/roblox")
local fs = require("@lune/fs")
local lib = rb.deserializeModel(fs.readFile("shared/Static.rbxm"))[1]
local count = 0
for _,group in lib:GetChildren() do
	assert(#group:GetChildren() == group:GetAttribute("PartCount"))
	for _,part in group:GetChildren() do
		assert(part.MeshId:match("^rbxassetid://%d+$"),group.Name)
		assert(part.TextureID:match("^rbxassetid://%d+$"),group.Name)
		assert((part.InitialSize - part.Size*.28).Magnitude < .001)
		assert(not part.CanCollide and part.Anchored and not part.CanQuery and not part.CanTouch)
		local pivot = part.CFrame*part.PivotOffset
		assert((pivot.Position-part:GetAttribute("Rest").Position).Magnitude < .001)
		assert(pivot.LookVector.Z < -.999)
		count += 1
	end
end
for i=1,44 do assert(lib["Pet"..i].Head) end
assert(count==499 and lib.Pet8:GetAttribute("PartCount")==13)
assert(lib.Pet10:GetAttribute("PartCount")==28)
for _,p in lib.Pet10:GetChildren() do
	assert(p.TextureID==lib:GetAttribute("Emberwing"))
end
assert(lib.Pet7:GetAttribute("PartCount")==10)
for _, name in {"Body","Head","Tail","Jaw","EarLeft","EarRight","Left","Right","RearLeft","RearRight"} do
	assert(lib.Pet7[name].TextureID == lib:GetAttribute("DunePup"))
end
for _, name in {"Body","Head","Tail","Left","Right","ArmLeft","ArmRight","RearLeft","RearRight","ClawLeft","ClawRight","PincerLeft","PincerRight"} do
	assert(lib.Pet8[name].TextureID == lib:GetAttribute("Sandpinch"))
end
print(count,"static mesh templates passed")
