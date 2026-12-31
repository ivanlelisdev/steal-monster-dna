local fs = require("@lune/fs")
local config = require("../shared/Config")
local looks = require("../shared/MutationLook")
local root = require("@lune/process").args[1] .. "/"
for _, file in fs.readDir(root) do
	local src = buffer.fromstring(fs.readFile(root .. file))
	local edge = math.sqrt(buffer.len(src)/4)
	local size = math.min(512,edge)
	assert(edge%size==0)
	for id, variant in config.mutations do
		local paint = looks.palette(variant)
		if paint then
			local dst = looks.pixels(src,edge,size,paint)
			fs.writeFile(root .. id .. "_" .. file,buffer.tostring(dst))
		end
	end
end
