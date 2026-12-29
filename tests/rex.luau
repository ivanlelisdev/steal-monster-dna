-- Run in the Studio client during Play. Every hinge must track its parent through turns and stops.
local M = require(game.ReplicatedStorage.Shared.Models)
local rigs = {}
for _, id in {24, 43} do
    local m = M.make(id, 1)
    m:ScaleTo(if id == 24 then 0.7 else 1.2)
    m.Parent = workspace
    local skin = assert(m:WaitForChild("Sculpt", 8))
    assert(#skin:GetChildren() == (if id == 24 then 8 else 6) and skin.Head.TextureContent ~= Content.none)
    table.insert(rigs, m)
end
local frames = 0
for _, pose in {"idle", "walk", "run", "idle", "run", "extract", "attack", "celebrate"} do
    local t = 0
    while t < .85 do
        t += game:GetService("RunService").Heartbeat:Wait()
        frames += 1
        for i, m in rigs do
            local s = m.Sculpt
            M.animate(m, pose, t, CFrame.new(i * 6, 100, t) * CFrame.Angles(0, t, 0))
            for _, part in s:GetChildren() do
                if part == s.Body then continue end
                local p = if part == s.Jaw then s.Head else s.Body
                local offset = part:GetAttribute("Rest").Position - p:GetAttribute("Rest").Position
                local drift = p:GetPivot():PointToObjectSpace(part:GetPivot().Position) - offset * m:GetScale()
                assert(drift.Magnitude < .001, part.Name)
            end
        end
    end
end
for _, m in rigs do m:Destroy() end
return frames
