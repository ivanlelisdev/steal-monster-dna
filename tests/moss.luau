-- Studio Play client. Measure contact using the actual exported knuckles and feet.
local shared = game.ReplicatedStorage.Shared
local M = require(shared.Models)
local E = game:GetService("EncodingService")
local function decode(s)
	return E:Base64Decode(buffer.fromstring(s))
end
local data = E:DecompressBuffer(decode(shared.Geometry["2"].Value:sub(3)), Enum.CompressionAlgorithm.Zstd)
local m = M.make(2, 1)
m.Parent = workspace
local skin = assert(m:WaitForChild("Sculpt", 12))
local samples = {}
for _, row in game:GetService("HttpService"):JSONDecode(buffer.tostring(data)) do
	local part = skin[row[1]]
	local coords = decode(row[4])
	local points = {}
	for j = 0, buffer.len(coords)-1, 6 do
		local v = Vector3.new(buffer.readi16(coords,j), buffer.readi16(coords,j+2), buffer.readi16(coords,j+4))/4096
		if v.Y < 0.55 then table.insert(points, v - Vector3.new(table.unpack(row[2]))) end
	end
	samples[part] = points
end
local frames = 0
for _, scale in {0.65, 1.5} do
	m:ScaleTo(scale)
	for _, pose in {"idle","walk","run","idle","run","attack","celebrate","extract","sleep"} do
		for i = 0, 30 do
			local t = i/30
			local base = CFrame.new(0,100,t)*CFrame.Angles(0,t*3,0)
			M.animate(m,pose,t,base)
			local planted = 0
			for part, points in samples do
				local cf = base:ToObjectSpace(part:GetPivot())
				local d = cf.Position/scale - part:GetAttribute("Rest").Position
				assert(math.abs(d.Y)<0.21 and math.abs(d.X)+math.abs(d.Z)<0.001,pose..part.Name)
				local y = math.huge
				for _, v in points do y = math.min(y,(cf*(v*scale)).Y/scale) end
				assert(y > -0.001,pose..part.Name..y)
				if y < 0.001 then planted += 1 end
			end
			assert(planted >= 2,pose..i)
			frames += 1
		end
	end
end
m:Destroy()
return frames
