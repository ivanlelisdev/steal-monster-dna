-- Local plot coordinates in studs. The public edge and service lane never move.
local Base = {}
-- Enable only with the verified BaseV04 registry in the same build.
Base.enabled = false
Base.maxSlots = 14
Base.prices = { [9] = 24e12, [10] = 48e12, [11] = 96e12, [12] = 192e12, [13] = 384e12, [14] = 768e12 }

function Base.layout(slots, chambers)
	assert(slots >= 3 and slots <= Base.maxSlots and slots % 1 == 0)
	assert(chambers >= 1 and chambers <= 3 and chambers % 1 == 0)
	local level = slots - 2
	local rear = 12 + 12 * math.floor((level - 1) / 3)
	local plan = { level = level, rear = rear, posts = {}, spans = {}, homes = {}, tubes = {}, gate = if level == 1
		then 6
		else 6.7 }
	local function post(x, z, yaw)
		table.insert(plan.posts, { x = x, z = z, yaw = yaw })
	end
	local function span(x, z, yaw, length)
		table.insert(plan.spans, { x = x, z = z, yaw = yaw, length = length })
	end
	for _, side in { -1, 1 } do
		for x = 16, 32, 8 do
			local prev = if x == 16 then plan.gate else x - 8
			post(side * x, -24, 0)
			span(side * (prev + x) / 2, -24, 0, x - prev)
		end
		local count = math.round((rear + 24) / 8)
		local step = (rear + 24) / count
		for i = 1, count do
			post(side * 32, -24 + i * step, -side * math.pi / 2)
			span(side * 32, -24 + (i - 0.5) * step, -side * math.pi / 2, step)
		end
	end
	for x = -28, 28, 8 do
		span(x, rear, math.pi, 8)
		if x < 28 then
			post(x + 4, rear, math.pi)
		end
	end
	local rows = math.ceil(slots / 4)
	for i = 1, slots do
		local row = math.floor((i - 1) / 4)
		local cols = math.min(4, slots - row * 4)
		plan.homes[i] = { x = ((i - 1) % 4 - (cols - 1) / 2) * 15, z = -9 + (row + 0.5) * (rear + 7) / rows }
	end
	for i = 1, chambers do
		plan.tubes[i] = 20 + (i - (chambers + 1) / 2) * 7
	end
	return plan
end

return Base
