--!native
-- Work from the current export, never from vertex IDs or hardcoded UV islands.
local Color = if game then Color3 else require("@lune/roblox").Color3
local Looks = {}
local ramps = {
	Golden = {"773005","FFA909","FFF1A1"},
	Frozen = {"13429C","49CFFF","E7FFFF"},
	Magma = {"1E1328","542234","FFB31A"},
	Galaxy = {"0B0738","38248F","CC7FFF"},
	Toxic = {"1C3435","72D908","FAFF75"},
	Storm = {"1B1D58","555CF4","AAF8FF"},
	Void = {"09051B","24133D","A451FF"},
	Crystal = {"422788","B165FF","FFF6FF"},
	Mossy = {"25411C","67A829","E2FB70"},
	Obsidian = {"0D081D","362E57","BEBAEA"},
}
local metals = {Golden=true, Bronze=true, Copper=true, Silver=true, Rosegold=true, Obsidian=true}
function Looks.palette(m)
	local name = m.name
	if name == "Normal" or name == "Big" or name == "Mini" then return nil end
	local ramp = ramps[name]
	local mid = ramp and Color.fromHex(ramp[2]) or m.color
	local low = ramp and Color.fromHex(ramp[1]) or mid:Lerp(Color.new(.045,.018,.09),.78)
	local high = ramp and Color.fromHex(ramp[3]) or mid:Lerp(Color.new(1,1,1),.78)
	local hot = Color.fromHex("FF4006")
	local rainbow = name == "Rainbow" or name == "Prismatic" or name == "Aurora"
	return function(c)
		local value = math.max(c.R,c.G,c.B)
		if value < .145 or (math.min(c.R,c.G,c.B) > .985) then return c end
		local t = math.clamp((.3*c.R + .5*c.G + .2*c.B)*.82 + value*.36,0,1)
		if name == "Galaxy" and t > .82 then
			return high:Lerp(Color.new(.53,.94,1),(t-.82)/.18)
		elseif rainbow then
			return Color.fromHSV((t*.94+c.R*.45-c.B*.32+mid.G)%1,.88-.27*t,.56+.44*t)
		elseif name == "Magma" and t > .58 then
			return hot:Lerp(high,(t-.58)/.42)
		end
		return if t < .52 then low:Lerp(mid,t/.52) else mid:Lerp(high,(t-.52)/.48)
	end
end

-- Quantize only the lookup key. Keep alpha, including transparent portrait edges.
function Looks.pixels(src, edge, size, paint)
	local dst = buffer.create(size*size*4)
	local lut = {}
	local step = edge/size
	for y=0,size-1 do
		local row = y*step*edge
		for x=0,size-1 do
			local i = (row+x*step)*4
			local r,g,b = buffer.readu8(src,i),buffer.readu8(src,i+1),buffer.readu8(src,i+2)
			local k = bit32.band(r,248)*1024 + bit32.band(g,248)*4 + bit32.rshift(b,3)
			local rgb = lut[k]
			if not rgb then
				local p = paint(Color.fromRGB(r,g,b))
				rgb = math.round(p.R*255)+math.round(p.G*255)*256+math.round(p.B*255)*65536
				lut[k] = rgb
			end
			buffer.writeu32(dst,(y*size+x)*4,rgb+buffer.readu8(src,i+3)*16777216)
		end
	end
	return dst
end

function Looks.finish(skin,m)
	local name = m.name
	local material = if metals[name] then Enum.Material.Metal
		elseif name == "Frozen" or name == "Crystal" then Enum.Material.Ice
		else Enum.Material.SmoothPlastic
	for _,part in skin:GetChildren() do part.Material = material end
end
return Looks
