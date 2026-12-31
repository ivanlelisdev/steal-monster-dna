local fs = require("@lune/fs")
local serde = require("@lune/serde")
local config = require("../shared/Config")
local looks = require("../shared/MutationLook")
local textures = require("../shared/MutationTextures")
local function read(name)
	return serde.decode("json",fs.readFile("assets/StaticExports/"..name..".json"))
end
local parts, manifest, ids = read("manifest"), read("variants"), read("variant_ids")
local count = 0
for id, m in config.mutations do
	local row = textures[id]
	assert((row ~= nil) == (looks.palette(m) ~= nil),m.name)
	if not row then continue end
	for species,atlas in manifest.maps do
		assert(parts["Pet"..species.."_01"][5] == atlas)
		for _,key in {atlas,"Portrait"..math.floor((tonumber(species)-1)/25)} do
			local hash = assert(manifest.hashes[id.."_"..key])
			assert(row[key] and row[key] == ids[hash],key)
		end
		count += 1
	end
end
for _,path in {"shared/Sculpt.luau","client/Portrait.luau"} do
	assert(not fs.readFile(path):find("EditableImage"),path)
end
print(count,"mutation and portrait combinations verified")
