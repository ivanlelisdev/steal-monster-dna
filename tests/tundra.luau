-- Studio Play server. Simulate the largest approach gap with disposable models and no live profile.
local lab = game.ServerScriptService.Lab
local Hunt = require(lab.Hunt)
local C = require(game.ReplicatedStorage.Shared.Config)
local count = 0
for _, dt in { 0.08, 0.1, 0.12 } do
	for _, stat in { 1920000, 5000000 } do
		for _, percent in { 25, 100, 200 } do
			for _, dist in { 240, 312, 360 } do
				local v = C.walkSpeed(stat)
				local g = {
					zone = 3,
					model = Instance.new("Model"),
					pos = Vector3.new(0, 0, -dist - 36),
					intensity = percent,
					released = 0,
				}
				local p =
					{ guardian = g, personal = Instance.new("Part"), send = function() end, data = { speed = stat } }
				if stat == 5000000 then
					g.headStart = Vector3.new(0, 0, -dist)
				end
				for t = dt, dist / v, dt do
					Hunt.step(
						p,
						{ Position = Vector3.new(0, 0, -dist + v * t), AssemblyLinearVelocity = Vector3.zAxis * v },
						t,
						dt
					)
					if not p.guardian then
						break
					end
				end
				local escaped = p.guardian ~= nil
				Hunt.clear(p)
				p.personal:Destroy()
				assert(
					escaped == (stat == 5000000),
					string.format("dt=%g stat=%d intensity=%d distance=%d", dt, stat, percent, dist)
				)
				count += 1
			end
		end
	end
end
return count
