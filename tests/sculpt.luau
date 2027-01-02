-- Run in the Studio client during Play.
local M = require(game.ReplicatedStorage.Shared.Models)
local failed = {}
for i = 1, 44 do
	local m = M.make(i, 1)
	m:ScaleTo(2)
	m:PivotTo(CFrame.new(0, 30, -42))
	m.Parent = workspace
	local skin = m:WaitForChild("Sculpt", 2)
	if skin then
		assert(skin.Head:IsA("MeshPart"))
		if i == 10 then
			assert(#skin:GetChildren()==28 and skin.Head.SurfaceAppearance.EmissiveStrength>0)
			assert(skin.WingLeft.SurfaceAppearance and skin.FanRight.SurfaceAppearance)
		end
		for _,part in skin:GetChildren() do
			if (i==31 or i==36) and part.Name=="Mouth" then continue end
			assert(part.MeshId:match("^rbxassetid://%d+$") and part.TextureID:match("^rbxassetid://%d+$"), i)
		end
		-- At the end of a pen lap, every joint must meet the idle pose.
		M.animate(m, "walk", 0.61, nil, 0)
		local stopped = {}
		for _, part in skin:GetChildren() do
			stopped[part] = part:GetPivot()
		end
		M.animate(m, "idle", 0.61)
		for part, pivot in stopped do
			assert(part:GetPivot():FuzzyEq(pivot, 0.001), "Idle snap: " .. i .. " " .. part.Name)
		end
		if i == 20 or i == 8 then
			for _, side in {"Left", "Right"} do
				local arm, tip = skin[(if i == 8 then "Claw" else "Arm")..side], skin["Pincer"..side]
				local hinge = arm:GetPivot():PointToObjectSpace(tip:GetPivot().Position)
				for frame = 1, 60 do
					M.animate(m, "run", frame / 30)
					assert((arm:GetPivot():PointToObjectSpace(tip:GetPivot().Position) - hinge).Magnitude < 0.001)
				end
			end
		end
		if i == 5 or i == 40 or i == 17 or i == 29 or i == 41 then
			local function relative(part)
				return skin.Head:GetPivot():PointToObjectSpace(part:GetPivot().Position)
			end
			local hinge = relative(skin.Jaw)
			local trunk = skin:FindFirstChild("Trunk")
			assert((trunk ~= nil) == (i == 17 or i == 41))
			local socket = trunk and relative(trunk)
			for frame = 0, 90 do
				M.animate(m, if frame < 60 then "run" else "idle", frame / 30, CFrame.Angles(0, frame / 30, 0))
				assert((relative(skin.Jaw) - hinge).Magnitude < 0.001)
				if trunk then assert((relative(trunk) - socket).Magnitude < 0.001) end
			end
		end
		if i == 34 or i == 35 or i == 37 then
			if i == 34 then
				assert(#skin:GetChildren() == 10 and skin.Jaw and skin.WingLeft and skin.WingRight)
			elseif i == 37 then
				assert(#skin:GetChildren() == 11 and skin.Back and skin.Tail and skin.Throat and skin.Venom)
				assert(skin.ArmLeft and skin.ArmRight and skin.RearLeft and skin.RearRight)
			else
				assert(#skin:GetChildren() == 14 and skin.Back and skin.DripLeft and skin.DripRight)
				for _, pair in { "", "MidFront", "MidRear", "Rear" } do
					assert(skin[pair .. "Left"] and skin[pair .. "Right"])
				end
			end
			assert(skin.Body.TextureContent ~= Content.none, "Missing scale texture")
			local delta = skin.Jaw:GetAttribute("Rest").Position - skin.Head:GetAttribute("Rest").Position
			m:ScaleTo(6.8)
			for _, pose in { "idle", "walk", "dive", "attack", "run", "sleep", "run", "idle" } do
				for frame = 0, 30 do
					local t = frame / 30
					local base = CFrame.new(t, 30, -42) * CFrame.Angles(0, t, 0)
					M.animate(m, pose, t, base)
					for _, part in skin:GetChildren() do
						local parent = if part == skin.Jaw then skin.Head:GetPivot() else base
						local offset = if part == skin.Jaw then delta else part:GetAttribute("Rest").Position
						if part.Name == "Throat" then
							parent = skin.Head:GetPivot()
							offset -= skin.Head:GetAttribute("Rest").Position
						elseif part.Name:match("^Drip") or part.Name == "Venom" then
							parent = skin.Jaw:GetPivot()
							offset -= skin.Jaw:GetAttribute("Rest").Position
							assert(part:GetPivot().UpVector:Dot(base.UpVector) > 0.999)
						end
						assert((part:GetPivot().Position - parent * (offset * m:GetScale())).Magnitude < 0.001, pose .. part.Name)
					end
					local hinge = skin.Head:GetPivot():ToObjectSpace(skin.Jaw:GetPivot())
					local angle = math.deg(hinge:ToOrientation())
					if i == 37 then
						local throat = skin.Throat
						local ratio = throat.Size.Y / (throat.MeshSize.Y * m:GetScale())
						assert(math.abs(ratio - (1 - angle * .24 / (43 * .51))) < .001)
					end
					if pose ~= "run" or frame == 0 then
						assert(math.abs(angle) < 0.01)
					elseif i == 37 then
						local full = math.deg(0.91)
						local target = ({[5]=full/2, [10]=full, [17]=full-2, [26]=full, [30]=full})[frame]
						if target then assert(math.abs(angle + target) < 0.01) end
					elseif frame >= 12 then
						assert(math.abs(angle + (if i == 34 then 43 else 35)) < 0.01)
					end
				end
			end
			m:ScaleTo(2)
		elseif i == 15 then
			assert(#skin:GetChildren() == 4 and skin.WingLeft and skin.WingRight and skin.Orbit)
			for _, pose in { "idle", "walk", "run", "attack", "extract", "sleep", "celebrate", "idle" } do
				for frame = 0, 60 do
					local t = frame / 30
					M.animate(m, pose, t, CFrame.new(t, 30, -42) * CFrame.Angles(0, t, 0))
					for _, part in { skin.WingLeft, skin.WingRight, skin.Orbit } do
						local rest = part:GetAttribute("Rest").Position - skin.Head:GetAttribute("Rest").Position
						local offset = skin.Head:GetPivot():PointToObjectSpace(part:GetPivot().Position)
						assert((offset - rest * m:GetScale()).Magnitude < 0.001, pose .. part.Name)
					end
				end
			end
		elseif i == 1 or i == 6 or i == 11 or i == 31 or i == 32 or i == 33 or i == 36 then
			assert(#skin:GetChildren() == (if i == 11 then 6 elseif i == 33 or i == 36 then 9 elseif i >= 31 then 8 else 7))
			if i == 11 then
				assert(skin.Left and skin.Right and skin.RearLeft and skin.RearRight)
			end
			if i == 6 then
				assert(skin.Left and skin.Right and skin.RearLeft and skin.RearRight and skin.Tail)
			elseif i == 32 or i == 33 then
				if i == 33 then assert(skin.Tongue and skin.ArmLeft and skin.ArmRight and skin.RearLeft and skin.RearRight) end
				assert(skin.Jaw and skin.Back and skin.Body.TextureContent ~= Content.none)
				m:ScaleTo(3.4)
			elseif i == 31 or i == 36 then
				assert(skin.ArmLeft and skin.ArmRight and skin.RearLeft and skin.RearRight and skin.Back)
				assert(skin.Mouth and skin.Mouth.TextureContent ~= Content.none)
				local other = M.make(i, 1)
				other.Parent = workspace
				local second = assert(other:WaitForChild("Sculpt", 3))
				local mesh = skin.Mouth.MeshContent.Object
				assert(mesh ~= second.Mouth.MeshContent.Object)
				local closed = mesh:GetCenter()
				M.animate(m, "run", 0)
				M.animate(m, "run", 0.4)
				assert((mesh:GetCenter() - closed).Magnitude > 0.01)
				assert((second.Mouth.MeshContent.Object:GetCenter() - closed).Magnitude < 0.001)
				M.animate(m, "idle", 0.5)
				assert((mesh:GetCenter() - closed).Magnitude < 0.001)
				other:Destroy()
				m:ScaleTo(3.4)
			end
			for _, pose in { "idle", "walk", "run", "attack", "extract", "sleep", "celebrate", "idle" } do
				for frame = 0, 60 do
					local t = frame / 30
					local base = CFrame.new(t, 30, -42) * CFrame.Angles(0, t, 0)
					M.animate(m, pose, t, base)
					local body = skin.Body
					for _, part in skin:GetChildren() do
						if i == 36 and part.Name == "Tail" then
							local pitch = body:GetPivot():ToObjectSpace(part:GetPivot()):ToOrientation()
							local target = if pose == "run" then ({[0]=0, [10]=-0.055, [35]=-0.035})[frame] else 0
							if target then assert(math.abs(pitch - target) < 0.001, pose .. frame) end
						end
						if part.Name == "Tongue" then
							local offset = skin.Jaw:GetPivot():ToObjectSpace(part:GetPivot())
							local u = if pose == "run" then math.min(frame / 8, 1) else 0
							local z = -0.1481 * u * u * (3 - 2 * u) * m:GetScale()
							assert(offset:FuzzyEq(CFrame.new(0, 0, z), 0.001), pose .. frame)
							continue
						end
						if part.Name == "Jaw" then
							local hinge = skin.Head:GetPivot():ToObjectSpace(part:GetPivot())
							local rest = part:GetAttribute("Rest").Position - skin.Head:GetAttribute("Rest").Position
							assert((hinge.Position - rest * m:GetScale()).Magnitude < 0.001, pose)
							local degrees = -math.deg(hinge:ToOrientation())
							local target = if pose == "run" then ({ [0]=0, [8]=35, [13]=31, [29]=34, [60]=34 })[frame] else 0
							if target then assert(math.abs(degrees - target) < 0.05, pose .. frame) end
							continue
						end
						if part.Name == "Mouth" then
							assert(part:GetPivot():FuzzyEq(skin.Head:GetPivot(), 0.001), pose)
							continue
						end
						local rest = part:GetAttribute("Rest").Position - body:GetAttribute("Rest").Position
						local delta = part:GetPivot().Position - body:GetPivot().Position
						local frameOfReference = base
						if i ~= 1 and (part == skin.Head or part.Name == "Back" or part.Name == "Tail") then
							frameOfReference = body:GetPivot()
						end
						assert(
							(delta - frameOfReference:VectorToWorldSpace(rest * m:GetScale())).Magnitude < 0.001,
							pose .. part.Name
						)
						if i ~= 1 and not ((i == 32 or i == 33) and part.Name:match("^Rear")) and (part.Name:match("Left$") or part.Name:match("Right$")) then
							local rotation = base:ToObjectSpace(part:GetPivot())
							assert(
								rotation.LookVector.Y * (part.Name:match("^Rear") and -1 or 1) >= -0.001,
								"Buried limb"
							)
						end
					end
				end
			end
		end
		for _, pose in { "idle", "walk", "run", "extract" } do
			M.animate(m, pose, 0.61)
			assert((skin.Head:GetPivot().Position - m:GetPivot().Position).Magnitude < 10)
		end
	else
		table.insert(failed, i)
	end
	m:Destroy()
end
assert(#failed == 0, "Missing meshes " .. table.concat(failed, ","))
return "44 client models passed"
