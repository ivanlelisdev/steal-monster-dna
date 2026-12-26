local K = require(script.Parent.Kit)
local hex, white = Color3.fromHex, Color3.new(1, 1, 1)
local colors = {
	"7AFB3D",
	"18E98E",
	"DAECFF",
	"FFCE22",
	"43ABFF",
	"C281FF",
	"FF445D",
	"80F7FF",
	"FF83DF",
	"9067FF",
	"FFE77A",
	"D05AFF",
	"86D8FF",
	"FF70BA",
}
local rainbow = { "FF4D79", "FFD321", "48FF97", "5088FF" }

local function group(parent, x, y)
	local frame = K.box(parent, x, y, 0, 0, K.ink)
	frame.BackgroundTransparency = 1
	return frame
end

local function oval(parent, x, y, w, h, color)
	local part = K.box(parent, x, y, w, h, color)
	K.new("UICorner", part, { CornerRadius = UDim.new(1, 0) })
	return part
end

local function star(parent, x, y, color)
	local gem = K.box(parent, x - 2, y - 2, 4, 4, color)
	gem.Rotation = 45
	K.box(parent, x - 1, y - 5, 2, 10, color)
	K.box(parent, x - 4, y - 1, 8, 2, color)
end

return function(tag)
	local icon = group(tag, 18, 20)
	icon.Name = "Clover"
	local back = group(icon, 0, 0)
	local stem = K.box(icon, 0, 0, 4, 23, K.green, 2)
	stem.Rotation = -16
	local blades = {}
	-- Draw all four outlines first so the heart tips join at their center.
	for _, pad in { 2, 0 } do
		for i = 1, 4 do
			local leaf = group(icon, 0, 0)
			leaf.Rotation = i * 90
			local tip = K.box(leaf, -5 - pad, -13 - pad, 10 + 2 * pad, 10 + 2 * pad, K.ink)
			tip.Rotation = 45
			local left = oval(leaf, -9 - pad, -17 - pad, 10 + 2 * pad, 10 + 2 * pad, K.ink)
			local right = oval(leaf, -1 - pad, -17 - pad, 10 + 2 * pad, 10 + 2 * pad, K.ink)
			if pad == 0 then
				blades[i] = { tip, left, right }
				oval(leaf, -6, -15, 4, 2, white).Rotation = -34
			end
		end
	end
	local front = group(icon, 0, 0)
	local orbit = group(icon, 0, 0)
	local previous, tint
	return function(tier, time, pulse, effects)
		if tier ~= previous then
			previous = tier
			tint = hex(colors[tier])
			back:ClearAllChildren()
			front:ClearAllChildren()
			orbit:ClearAllChildren()
			stem.BackgroundColor3 = tint
			for i, pieces in blades do
				local face = tier == 9 and hex(rainbow[i]) or tint
				if tier == 12 or tier == 14 then
					face = face:Lerp(K.ink, 0.52)
				end
				if i == 2 or i == 3 then
					face = face:Lerp(K.ink, 0.23)
				end
				for _, piece in pieces do
					piece.BackgroundColor3 = face
				end
				for j = 1, math.min(tier - 1, 3) do
					local layer = group(back, -3 * j, 2 * j)
					layer.Rotation = i * 90
					K.box(layer, -8, -17, 16, 16, face:Lerp(K.ink, 0.6 - j * 0.1), 1.5)
				end
			end
			if tier >= 3 then
				star(front, 9, -12, white)
			end
			if tier == 4 then
				star(front, -12, 7, hex("FFF492"))
			elseif tier == 5 then
				for _, tilt in { -30, 30 } do
					local ring = oval(front, -21, -5, 42, 10, tint)
					ring.Rotation = tilt
					ring.BackgroundTransparency = 1
					K.new("UIStroke", ring, { Thickness = 1.5, Color = hex("A4FDFF") })
				end
			elseif tier == 6 then
				local bolt = group(front, -3, -2)
				bolt.Rotation = -22
				for i = 0, 2 do
					K.box(bolt, -1 + i, -8 + i * 5, 3, 9, white).Rotation = i == 1 and -47 or 45
				end
			elseif tier == 7 or tier == 8 or tier >= 13 then
				local count = tier == 7 and 5 or 10
				for i = 1, count do
					local ray = group(back, 0, 0)
					ray.Rotation = i * 360 / count
					local shard = K.box(ray, -3, -24 - i % 2 * 3, 6, 12, tier == 7 and hex("FF913B") or tint)
					shard.Rotation = 32
					K.box(ray, -1, -24 - i % 2 * 3, 2, 8, white).Rotation = 32
				end
			elseif tier == 11 then
				for _, side in { -1, 1 } do
					for i = 0, 2 do
						oval(back, side * 18 - 11, -15 + i * 5, 19 - i * 3, 6, white).Rotation = -side * 32
					end
				end
				local halo = oval(front, -11, -23, 22, 6, tint)
				halo.BackgroundTransparency = 1
				K.new("UIStroke", halo, { Color = tint, Thickness = 2 })
			end
			if tier >= 10 and tier ~= 11 then
				local ring = oval(front, -23, -6, 46, 12, tint)
				ring.Rotation = -25
				ring.BackgroundTransparency = 1
				K.new("UIStroke", ring, { Thickness = 2, Color = tier == 10 and white or tint })
				for i = 1, 3 do
					local arm = group(orbit, 0, 0)
					arm.Rotation = i * 120
					star(arm, 0, -20, i == 1 and tint or white)
				end
				if tier == 12 or tier == 14 then
					oval(front, -6, -6, 12, 12, K.ink)
				end
			end
		end
		local t = effects and time or 0
		icon.Rotation = -13 + pulse * 16
		if tier >= 10 then
			orbit.Rotation = (t * 110) % 360
		end
		if tier == 9 then
			return Color3.fromHSV((t * 0.5) % 1, 0.72, 1)
		end
		return tint
	end
end
