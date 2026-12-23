local Vector3 = if game then Vector3 else require("@lune/roblox").Vector3
local Layout = { centers = {}, width = 56 }
for i = 1, 5 do
	Layout.centers[i] = Vector3.new((i - 3) * Layout.width, 0, -44 - 18 * i)
end

function Layout.zone(position)
	local lane = math.floor(position.X / Layout.width + 3.5)
	if lane < 1 or lane > 5 then
		return -1
	end
	if position.Z >= 0 then
		return 0
	end
	if position.Z < Layout.centers[lane].Z - 24 then
		return -1
	end
	return lane
end

for i, center in Layout.centers do
	assert(Layout.zone(center) == i and Layout.zone(center * Vector3.new(1, 1, 0)) == 0)
end
return Layout
