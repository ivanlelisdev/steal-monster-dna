-- Run the real profile module against an in-memory UpdateAsync implementation.
local serde = require("@lune/serde")
local luau = require("@lune/luau")
local fs = require("@lune/fs")
local C = require("../shared/Config")
local E = require("../server/Economy")
local records = {}
local retries, tokens = 0, 0
local services = {}
function services:IsStudio()
	return self.studio == true
end
function services:GetDataStore()
	return self
end
function services:GetService()
	return self
end
function services:GenerateGUID()
	tokens += 1
	return tostring(tokens)
end
function services:JSONDecode(data)
	return serde.decode("json", data)
end
function services:JSONEncode(data)
	return serde.encode("json", data)
end
function services:UpdateAsync(key, cb)
	if retries > 0 then
		retries -= 1
		error("simulated outage")
	end
	local value = cb(records[key])
	if value then
		records[key] = value
	end
	return value
end
services.ReplicatedStorage = { Shared = { Config = C } }
local loadProfiles = luau.load(fs.readFile("server/Profiles.luau"), {
	environment = {
		game = services,
		script = { Parent = { Economy = E } },
		require = function(x)
			return x
		end,
		task = { wait = function() end },
		warn = function() end,
	},
})
local Profiles = loadProfiles()
local a, b = { UserId = 1 }, { UserId = 2 }
retries = 3
local p = Profiles.open(a)
assert(p and not Profiles.open(a))
local q = Profiles.open(b)
assert(q and p.data ~= q.data)
E.escape(p.data, 2, 75)
assert(Profiles.save(p, false))
p.data.dna[1].percent = 100
assert(records.p1.data.dna[1].percent == 75)
assert(Profiles.save(p, true))
local resumed = Profiles.open(a)
assert(resumed.data.dna[1].percent == 100 and #q.data.dna == 0)
records.p1.expires = 0
local new = Profiles.open(a)
assert(new and not Profiles.save(resumed, true) and records.p1.token == new.token)
retries = 4
assert(not Profiles.save(new, false))
assert(Profiles.save(new, true))
records.p1.data.version = 9
assert(not Profiles.open(a))
services.studio = true
local studio = loadProfiles()
local temporary = studio.open(a)
assert(temporary.last == nil, "Studio profiles must not start a DataStore lease")
assert(studio.save(temporary, false) and temporary.last == nil)
assert(records.p1.data.version == 9)
print("Profile checks passed")
