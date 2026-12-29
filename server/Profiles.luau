local C = require(game.ReplicatedStorage.Shared.Config)
local E = require(script.Parent.Economy)
local studio = game:GetService("RunService"):IsStudio()
local store = not studio and game:GetService("DataStoreService"):GetDataStore("MonsterLab1")
local Http = game:GetService("HttpService")
local Profiles = {}
local function update(profile, callback)
	for i = 1, 4 do
		local ok, result = pcall(function()
			return store:UpdateAsync(profile.key, callback)
		end)
		if ok then
			return result
		end
		warn("DNA profile error", result)
		if i < 4 then
			task.wait(i)
		end
	end
end
function Profiles.open(player)
	if studio then
		return { data = E.load(nil, os.time()) }, 0
	end
	local p = { key = "p" .. player.UserId, token = Http:GenerateGUID(false), last = os.time() }
	local record = update(p, function(old)
		if old and old.token and old.token ~= p.token and old.expires > os.time() then
			return nil
		end
		if old and old.data and (old.data.version or 0) > 1 then
			return nil
		end
		return { token = p.token, expires = os.time() + C.lease, data = old and old.data }
	end)
	if not record then
		return nil
	end
	p.data, p.offline, p.away = E.load(record.data, os.time())
	return p, p.offline
end
function Profiles.save(p, release)
	if studio then
		return true
	end
	while p.saving do
		task.wait()
	end
	if p.closed then
		return false
	end
	p.saving = true
	local now = os.time()
	p.data.saved = now
	local snapshot = Http:JSONDecode(Http:JSONEncode(p.data))
	local result = update(p, function(old)
		if not old or old.token ~= p.token then
			return nil
		end
		return { token = if release then nil else p.token, expires = now + C.lease, data = snapshot }
	end)
	p.saving = false
	if release then
		p.closed = true
	end
	if result then
		p.last = now
		return true
	end
	warn("DNA save not confirmed", p.key)
	return false
end
return Profiles
