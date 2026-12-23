-- In a disposable Studio Play client, set ID and run once per trail.
-- Capture at (6,1169,13) looking at (0,1161.8,4) at 1186 x 584.
local ID = 4
game.Players.LocalPlayer.PlayerGui.Splice.Enabled = false
game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
local old = workspace:FindFirstChild("CardSet")
if old then
	old:Destroy()
end
local f = Instance.new("Folder", workspace)
f.Name = "CardSet"
local v, cf, rot = Vector3.new, CFrame.new, CFrame.Angles
workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
workspace.CurrentCamera.CFrame = CFrame.lookAt(v(6, 1169, 13), v(0, 1161.8, 4))
task.wait(0.2)
local function part(x, y, z, w, h, d, c, r)
	local p = Instance.new("Part")
	p.Anchored = true
	p.Size = v(w, h, d)
	p.CFrame = cf(x, y + 1160, z) * (r or CFrame.identity)
	p.Color = Color3.fromHex(c)
	p.Parent = f
	return p
end
local grass = part(0, -2, 0, 17, 4, 40, "66ce39")
grass.TopSurface = Enum.SurfaceType.Studs
part(0, -0.03, 0, 8, 0.2, 40, "626584").TopSurface = Enum.SurfaceType.Studs
for s = -1, 1, 2 do
	for i = -3, 3 do
		local z = i * 5 + 2 * s
		part(3.8 * s, 0.08, z, 0.16, 0.05, 2.8, "c2cee4")
		if i % 2 == 0 then
			part(6.45 * s, 1.49, z, 1, 3, 1, "804023")
			part(6.45 * s, 3.4, z, 3.2, 2.6, 3.2, "29872a").TopSurface = Enum.SurfaceType.Studs
			part(6.45 * s, 5, z, 2.5, 1, 2.4, "66cf32").TopSurface = Enum.SurfaceType.Studs
		else
			part(5.7 * s, 0.41, z, 1.27, 0.95, 1.5, "9caaba", rot(0, 0.4, 0))
			part(6.6 * s, 0.27, z + 0.9, 0.8, 0.6, 0.8, "737988")
		end
	end
end
part(0, 2.92, 0, 1.81, 1.86, 1, "fafafa", rot(-0.29, 0.12, 0))
part(0, 4.46, -0.46, 1.41, 1.42, 1.42, "ffb81d", rot(-0.12, 0, 1.57)).Shape = Enum.PartType.Cylinder
part(0, 3.49, 0.39, 1.48, 0.55, 0.53, "d5e2ff")
for s = -1, 1, 2 do
	part(s * 1.31, 2.79, s * 0.71, 0.77, 1.62, 0.85, "ffffff", rot(-s * 0.91, 0, -0.17 * s))
	part(s * 1.44, 2.24, s * 1.43, 0.74, 0.68, 0.77, "ffbc1c", rot(-s * 0.91, 0, 0))
	part(s * 0.49, 1.39, -s * 0.39 + 0.26, 0.88, 1.62, 0.9, "191836", rot(0.76 * s, 0, 0))
	part(s * 0.49, 0.77, -s * 0.77 + 0.37, 0.94, 0.68, 1.2, "f1f5ff", rot(0.76 * s, 0, 0))
end
local emitter = part(0, 3, 0, 0.1, 0.1, 0.1, "ffffff")
emitter.Transparency = 1
local equip = require(game.Players.LocalPlayer.PlayerScripts.Lab.TrailFX)
local fx = equip(emitter, ID, 3)
f.Destroying:Connect(fx.clear)
-- Hold the simulated run while Studio takes the screenshot.
for j = 0, 36 do
	emitter.Position = v(0, 1163, 16 - j * 16 / 36)
	fx.step(emitter.Position, j / 45)
	for _, s in fx.strands do
		s.t.Lifetime = 8
	end
	game:GetService("RunService").RenderStepped:Wait()
end
for _, p in fx.particles do
	p.Enabled = false
	p.TimeScale = 0
end
return "built"
