-- Run once in a disposable Studio server command session, then stop Play.
-- This creates its own guardians for the command session.
local S = game.ServerScriptService.Lab
local H = require(S.Hunt)
local E = require(S.Economy)
local L = require(game.ReplicatedStorage.Shared.Layout)
H.build()
local a, b = { data = E.defaults(), send = function() end }, { data = E.defaults(), send = function() end }
a.data.slow = true
a.data.money = 0
b.data.money = 0
for i = 1, 5 do
	local r = { Position = L.centers[i] + Vector3.new(0, 2, 15) }
	H.start(a, r, 0)
	H.start(b, r, 0)
	assert(a.guardian and not b.guardian, "ownership")
	H.release(a, 4)
	H.step(a, r, 5, 0.1)
	assert(a.guardian.pos ~= L.centers[i], "pursuit")
	for j = i - 1, 1, -1 do
		r.Position = L.centers[j]
		H.step(a, r, 6, 0.1)
		assert(a.guardian and a.guardian.zone == i and #a.data.dna == i - 1, "early reward or lost pursuit")
	end
	r.Position = Vector3.new(r.Position.X, 2, 1)
	H.step(a, r, 6, 0.1)
	assert(#a.data.dna == i and a.data.dna[i].percent == 100 and #b.data.dna == 0, "reward isolation")
end
return "5 route simulations passed"
