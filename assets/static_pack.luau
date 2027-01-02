-- Run after static_export.py and Studio import. Each part retains its Blender pivot.
local rb = require("@lune/roblox")
local fs = require("@lune/fs")
local decode = require("@lune/serde").decode
local path = "assets/StaticExports/"
local entries = decode("json",fs.readFile(path.."manifest.json"))
local library = rb.Instance.new("Folder")
library.Name = "Static"
local textures = decode("json",fs.readFile(path.."assets.json"))
for k,v in textures do library:SetAttribute(k,"rbxassetid://"..v) end
local turn = rb.CFrame.Angles(0,math.pi,0)
local function vector(t) return rb.Vector3.new(table.unpack(t)) end
for line in fs.readFile(path.."import.jsonl"):gmatch("[^\r\n]+") do
	for key, data in decode("json",line) do
		local name,center,size,pivot,atlas = table.unpack(assert(entries[key]))
		local group = key:match("^(.+)_%d+$")
		local folder = library:FindFirstChild(group)
		if not folder then
			folder=rb.Instance.new("Folder")
			folder.Name=group
			folder.Parent=library
		end
		local part = rb.Instance.new("MeshPart")
		part.Name = name
		part.MeshId = "rbxassetid://"..data["1"]
		part.TextureID = assert(library:GetAttribute(atlas))
		part.InitialSize = rb.Vector3.new(data["2"],data["3"],data["4"])
		part.Size = vector(size)
		assert((part.Size*.28-part.InitialSize).Magnitude < .001,key)
		part.CFrame = rb.CFrame.new(vector(center))*turn
		local rest = rb.CFrame.new(vector(pivot))
		part.PivotOffset = part.CFrame:Inverse()*rest
		part:SetAttribute("Rest",rest)
		part.Anchored = true
		part.CanTouch,part.CanQuery,part.CanCollide = false,false,false
		part.Color = rb.Color3.new(1,1,1)
		part.Material = if atlas == "Swatches" or atlas == "Sandpinch" then rb.Enum.Material.SmoothPlastic else rb.Enum.Material.Slate
		part.DoubleSided = true
		part.Parent = folder
		entries[key]=nil
	end
end
assert(next(entries)==nil)
for _,folder in library:GetChildren() do
	folder:SetAttribute("PartCount",#folder:GetChildren())
end
fs.writeFile("shared/Static.rbxm",rb.serializeModel({library}))
