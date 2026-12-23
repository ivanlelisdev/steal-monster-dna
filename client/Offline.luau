local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local hex = Color3.fromHex
local function duration(seconds)
	local minutes = math.floor(seconds / 60)
	if minutes == 0 then
		return "<1m"
	end
	if minutes < 60 then
		return minutes .. "m"
	end
	local hours = math.floor(minutes / 60)
	if hours >= 24 then
		return math.floor(hours / 24) .. "d " .. (hours % 24) .. "h"
	end
	return hours .. "h" .. (minutes % 60 == 0 and "" or " " .. (minutes % 60) .. "m")
end
return function(parent, amount, away, close)
	local hero = K.box(parent, 5, 5, 584, 233, hex("a951ff"), 4)
	K.new("UIGradient", hero, { Rotation = 90, Color = ColorSequence.new(hex("ffffff"), hex("723384")) })
	for i = 1, 3 do
		local r = 110 - i * 13
		local disc = K.box(hero, 120 - r, 117 - r, 2 * r, 2 * r, hex("fff8d7"))
		disc.BackgroundTransparency = 0.88
		K.new("UICorner", disc, { CornerRadius = UDim.new(1, 0) })
	end
	local cash = K.icon(hero, "Cash")
	cash.Size = UDim2.fromOffset(210, 210)
	cash.Position = UDim2.fromOffset(15, 12)
	for _, p in { { 40, 55 }, { 178, 42 }, { 192, 160 }, { 65, 180 } } do
		K.box(hero, p[1], p[2], 11, 11, hex("fff78e")).Rotation = 45
	end
	K.label(hero, "Your mutants earned", 235, 22, 337, 37, 28, hex("fff396"))
	K.label(hero, "+$" .. K.num(amount), 234, 60, 338, 82, 68, hex("89ff54")).UIStroke.Thickness = 4
	local clock = K.box(hero, 247, 157, 313, 50, K.ink, 2)
	K.label(clock, away and "Away for " .. duration(away) or "Offline earnings", 4, 0, 305, 50, 26)
	K.label(
		parent,
		string.format(
			"Mutants earn %d%% offline for up to %s",
			math.round(C.offlineShare * 100),
			duration(C.offlineCap)
		),
		4,
		244,
		586,
		38,
		22
	)
	local _, caption = K.button(parent, "Collect", 95, 287, 404, 60, K.green, close)
	caption.UITextSizeConstraint.MaxTextSize = 36
end
