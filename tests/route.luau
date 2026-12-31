-- Run in a disposable Studio server during Play after Hunt.build.
local S = game.ServerScriptService.Lab
local H = require(S.Hunt)
local E = require(S.Economy)
local tags = game:GetService("CollectionService")
-- Command sessions may use an isolated module cache.
local existing = {}
for _, part in tags:GetTagged("Specimen") do
	existing[part] = true
end
H.build()
local count = 0
assert(#tags:GetTagged("Guardian") == 0)
for zone = 1, 5 do
	local index = 0
	for _, part in tags:GetTagged("Specimen") do
		if existing[part] or part:GetAttribute("Zone") ~= zone then
			continue
		end
		index += 1
		local dir = CFrame.Angles(0, index * math.pi / 4, 0).LookVector
		local root =
			{ Position = part.Position - dir * (index == 9 and 0 or 9), CFrame = CFrame.lookAlong(Vector3.zero, dir) }
		local p = { data = E.defaults(), send = function() end }
		local now = 8 -- fixed daytime, independent of the live clock
		H.start(p, root, now - 4, part)
		assert(p.guardian.node and #tags:GetTagged("Guardian") == 0)
		H.step(p, root, now, 0.05)
		local start = p.guardian.pos
		assert((start - part.Position + Vector3.yAxis * 2.5 - dir * 16).Magnitude < 0.01)
		H.step(p, root, now + 1.2, 0.05)
		local approach = p.guardian.pos
		assert((approach-root.Position).Magnitude < (start-root.Position).Magnitude)
		H.step(p, root, now + 1.3, 0.01)
		assert(p.guardian.pos ~= approach)
		root.Position = Vector3.zAxis
		H.step(p, root, now + 1.4, 0.05)
		assert(#p.data.dna == 1 and not p.guardian and #tags:GetTagged("Guardian") == 0)
		count += 1
		if index == 9 then
			break
		end
	end
end
assert(count == 45)
return "45 spawn checks passed"
