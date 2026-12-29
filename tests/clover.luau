-- Studio Play client. Measure contact using the actual exported stem and feet.
local shared = game.ReplicatedStorage.Shared
local M = require(shared.Models)
local E = game:GetService("EncodingService")
local function decode(s)
	return E:Base64Decode(buffer.fromstring(s))
end
local data = E:DecompressBuffer(decode(shared.Geometry["3"].Value:sub(3)), Enum.CompressionAlgorithm.Zstd)
local m = M.make(3, 1)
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
local grip = skin.Right:GetAttribute("Rest"):ToObjectSpace(skin.Back:GetAttribute("Rest"))
local frames = 0
for _, scale in {0.65, 1.5} do
	m:ScaleTo(scale)
	for _, pose in {"idle","walk","run","idle","run","attack","celebrate","extract","sleep"} do
		for i = 0, 30 do
			local t = i/30
			local base = CFrame.new(0,100,t)*CFrame.Angles(0,t*3,0)
			M.animate(m,pose,t,base)
			local actual = skin.Right:GetPivot():ToObjectSpace(skin.Back:GetPivot())
			assert(actual:FuzzyEq(grip.Rotation + grip.Position*scale,0.001), "Grip drift")
			local planted = 0
			local lift = base:PointToObjectSpace(skin.RearLeft:GetPivot().Position).Y/scale
				- skin.RearLeft:GetAttribute("Rest").Position.Y
			for part, points in samples do
				local cf = base:ToObjectSpace(part:GetPivot())
				local d = cf.Position/scale - Vector3.yAxis*lift - part:GetAttribute("Rest").Position
				assert(d.Magnitude < 0.065,pose..part.Name)
				local y = math.huge
				for _, v in points do y = math.min(y,(cf*(v*scale)).Y/scale) end
				assert(y > -0.001,pose..part.Name..y)
				if y < 0.001 then planted += 1 end
			end
			if pose ~= "walk" and pose ~= "run" and pose ~= "celebrate" then assert(planted == 4,pose..i) end
			frames += 1
		end
	end
end
m:Destroy()
return frames


