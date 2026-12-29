-- Run in a Studio play client. Use isolated data and no gameplay remotes.
local player = game.Players.LocalPlayer
local create = require(player.PlayerScripts.Lab.Sidebar)
local gui = Instance.new("ScreenGui")
gui.Parent = player.PlayerGui
local panel = create(gui, function() end, function(card)
	Instance.new("ViewportFrame", card)
end)
local data = { slots = 8, chambers = 1, jobs = {}, dna = {}, pets = {} }
local function has(text)
	for _, v in panel.frame:GetDescendants() do
		if v:IsA("TextLabel") and v.Parent.Visible and v.Text == text then
			return true
		end
	end
	return false
end
panel.show(data, false)
assert(has("No active mutants"))
for id = 1, 8 do
	table.insert(data.pets, { id = id, uid = id, stage = 1, mutation = 1, equipped = true })
end
panel.show(data, false)
assert(has("8/8 Active") and has("Equip Best") and has("Unequip") and not has("View All"))
local list = panel.frame.ScrollingFrame
for _, y in { 0, 999, 0 } do
	list.CanvasPosition = Vector2.new(0, y)
	task.wait()
	panel.tick()
	local count = 0
	for _, card in list:GetChildren() do
		if card:FindFirstChildOfClass("ViewportFrame") then
			count += 1
		end
	end
	assert(count == 3, "Unexpected preview count " .. count)
end
panel.show(data, true)
assert(has("No bottled DNA"))
data.jobs = { { zone = 1, percent = 50, finish = 1 } }
data.dna = { { zone = 2, percent = 75, uid = 1 } }
panel.show(data, true)
assert(has("Ready!") and has("Full"))
data.jobs = {}
panel.show(data, true)
assert(has("Select") and not has("Clone") and not has("Upgrade Lab"))
panel.close()
assert(not panel.frame.Visible and #list:GetChildren() == 0)
gui:Destroy()
return "Sidebar checks passed"
