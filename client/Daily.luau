local K = require(script.Parent.Kit)
local cash = require(game.ReplicatedStorage.Shared.Config).daily
local hex = Color3.fromHex
local function card(parent, x, y, w, h, color)
	local f = K.box(parent, x, y, w, h, color, 3)
	K.new("UIGradient", f, { Rotation = 90, Color = ColorSequence.new(hex("ffffff"), hex("887499")) })
	return f
end
local function gift(f, x, y, size)
	local vp = K.icon(f, "Daily")
	vp.Position = UDim2.fromOffset(x, y)
	vp.Size = UDim2.fromOffset(size, size)
end
return function(parent, data, send, timers)
	local today = math.floor(workspace:GetServerTimeNow() / 86400)
	local ready = data.daily < today
	local done = data.dailyStep or (data.daily > 0 and 1 or 0)
	if ready and done == 7 then
		done = 0
	end
	local day = ready and done + 1 or done
	local hero = card(parent, 3, 4, 372, 212, hex("435cf7"))
	for _, p in { { 15, 38 }, { 126, 24 }, { 24, 154 }, { 143, 133 } } do
		K.box(hero, p[1], p[2], 9, 9, K.gold).Rotation = 45
	end
	gift(hero, 2, 24, 164)
	K.label(hero, "Day " .. day, 163, 14, 202, 34, 26, hex("fff099"))
	K.label(hero, "$" .. K.num(cash), 163, 49, 202, 55, 48, K.green)
	K.label(hero, "Daily cash", 163, 102, 202, 31, 22)
	if ready then
		K.button(hero, "Claim!", 174, 144, 180, 53, K.green, function()
			send("daily")
		end)
	else
		K.label(hero, "Claimed!", 166, 144, 196, 53, 32, K.green)
	end
	local week = card(parent, 386, 4, 205, 212, K.gold)
	local banner = K.box(week, 15, 13, 175, 36, K.red, 2)
	K.label(banner, "7 DAY TOTAL", 0, 0, 175, 36, 21)
	banner.Rotation = -3
	K.label(week, "$" .. K.num(7 * cash), 3, 56, 199, 56, 44)
	K.label(week, ready and "Resets in" or "Next gift in", 0, 116, 205, 31, 22)
	local clock = K.box(week, 10, 152, 185, 46, K.ink, 2)
	timers[K.label(clock, "", 0, 0, 185, 46, 26, K.gold)] = (today + 1) * 86400
	local colors = { "3e89fa", "25c7a1", "9757ff", "fc64be", "fa4859", "14cedf", "ffb621" }
	for i, c in colors do
		local tile = card(parent, 4 + (i - 1) * 85, 229, 76, 121, hex(c))
		if i == day then
			tile.UIStroke.Color = hex("ffec39")
			tile.UIStroke.Thickness = 4
		end
		K.label(tile, "Day " .. i, 0, 3, 76, 24, 18)
		if i <= done then
			K.label(tile, "✓", 2, 28, 72, 62, 42, K.green)
		else
			gift(tile, 7, 26, 62)
		end
		K.label(
			tile,
			i <= done and "Done" or "$" .. K.num(cash),
			0,
			90,
			76,
			25,
			19,
			i <= done and K.green or hex("ffffff")
		)
	end
end
