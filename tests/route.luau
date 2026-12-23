-- Run once in a disposable Studio server command session, then stop Play.
-- This creates its own guardians for the command session.
local S = game.ServerScriptService.Lab
local H = require(S.Hunt)
local E = require(S.Economy)
local L = require(game.ReplicatedStorage.Shared.Layout)
H.build()
local guards = game:GetService("CollectionService"):GetTagged("Guardian")
assert(#guards == 5)
H.patrol(1)
for _, model in guards do
	local i = model:GetAttribute("Zone")
	assert(model:GetAttribute("Pose") == "Walk" and (model:GetPivot().Position - L.centers[i]).Magnitude > 2)
end
H.patrol(4.5)
local positions = {}
for _, model in guards do
	assert(model:GetAttribute("Pose") == "Idle")
	positions[model:GetAttribute("Zone")] = model:GetPivot().Position
end
H.patrol(0.3)
for _, model in guards do
	assert(model:GetPivot().Position == positions[model:GetAttribute("Zone")])
end
H.patrol(2)
local byZone = {}
for _, model in guards do
	assert(model:GetAttribute("Pose") == "Walk")
	byZone[model:GetAttribute("Zone")] = model
end
local a, b = { data = E.defaults(), send = function() end }, { data = E.defaults(), send = function() end }
a.data.slow = true
a.data.money = 0
b.data.money = 0
for i = 1, 5 do
	local start = byZone[i]:GetPivot().Position
	assert(L.zone(start) == i)
	local r = { Position = start + Vector3.new(0, 2, 15) }
	H.start(a, r, 0)
	H.start(b, r, 0)
	assert(a.guardian and not b.guardian, "ownership")
	H.patrol(0.05)
	assert((a.guardian.pos - start).Magnitude < 0.01, "moved during extraction")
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
H.patrol(1)
for _, model in guards do
	assert(model:GetAttribute("Pose") == "Walk")
end
return "5 route simulations passed"
