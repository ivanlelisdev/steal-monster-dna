local storage = game:GetService("ReplicatedStorage").Shared
local Base = require(storage.BaseLayout)
local content = game:GetService("ContentProvider")
local tags = game:GetService("CollectionService")
local fx = require(script.Parent.BaseEffects)
local registry = storage:WaitForChild("BaseV04")
local active = {}
local loading = {}

local function preload(level)
	local template = registry:WaitForChild(string.format("L%02d", level), 10)
	assert(template, "Missing base tier")
	if loading[level] then
		assert(loading[level].Event:Wait(), "Base asset unavailable")
		return template
	end
	local signal = Instance.new("BindableEvent")
	loading[level] = signal
	local ok = pcall(function()
		assert(#template:GetChildren() == template:GetAttribute("PartCount"))
		local failed = false
		content:PreloadAsync(template:GetChildren(), function(_, status)
			if status ~= Enum.AssetFetchStatus.Success then
				failed = true
			end
		end)
		assert(not failed, "Base asset unavailable")
	end)
	loading[level] = nil
	signal:Fire(ok)
	assert(ok, "Base asset unavailable")
	return template
end

local function assemble(anchor, plan, ready)
	local template = ready or preload(plan.level)
	local model = Instance.new("Model")
	model.Name = "Fence"
	model:SetAttribute("Slots", plan.level + 2)
	model:SetAttribute("Chambers", #plan.tubes)
	for _, source in template:GetChildren() do
		local kind = source:GetAttribute("Module")
		local function place(x, z, yaw, stretch)
			local part = source:Clone()
			local localCF = source.CFrame
			if stretch then
				part.Size *= Vector3.new(stretch, 1, 1)
				localCF += Vector3.new(localCF.X * (stretch - 1), 0, 0)
			end
			part.CFrame = anchor.CFrame * CFrame.new(x, 0, z) * CFrame.Angles(0, yaw, 0) * localCF
			part.Parent = model
		end
		if kind == "Post" then
			for _, p in plan.posts do
				place(p.x, p.z, p.yaw)
			end
		elseif kind == "Span" then
			for _, p in plan.spans do
				place(p.x, p.z, p.yaw, p.length / 8)
			end
		elseif kind == "Entry" then
			place(0, -24, 0)
		elseif kind == "Chamber" then
			for _, x in plan.tubes do
				place(x, -16, 0)
			end
		elseif kind == "Console" then
			place(20, -16, 0)
		elseif kind == "Left" or kind == "Right" then
			place(20 + (math.sign(source.Position.X)) * (#plan.tubes - 2) * 3.5, -16, 0)
		elseif kind == "Dock" then
			place(20, -16, 0, (5 + 7 * #plan.tubes) / 19)
		else
			error(source.Name)
		end
	end
	return model
end

local function unwatch(anchor)
	local a = active[anchor]
	if not a then
		return
	end
	active[anchor] = nil
	for _, link in a.links do
		link:Disconnect()
	end
	if a.model then
		a.model:Destroy()
	end
end

local function watch(anchor)
	if active[anchor] then
		return
	end
	local a = { links = {}, token = 0 }
	active[anchor] = a
	local function warmNext()
		local slots = anchor:GetAttribute("Slots") or 3
		a.ready = nil
		if anchor:GetAttribute("OwnerId") == game.Players.LocalPlayer.UserId and slots < Base.maxSlots then
			local token = a.token
			task.defer(function()
				local ok, template = pcall(preload, slots - 1)
				if ok and a.token == token and anchor:GetAttribute("OwnerId") == game.Players.LocalPlayer.UserId then
					a.ready = template
				end
			end)
		end
	end
	table.insert(a.links, anchor:GetAttributeChangedSignal("OwnerId"):Connect(warmNext))
	local function refresh()
		a.token += 1
		local token = a.token
		task.defer(function()
			local function current()
				return active[anchor] == a and token == a.token and anchor.Parent ~= nil
			end
			if not current() then
				return
			end
			local plan = Base.layout(anchor:GetAttribute("Slots") or 3, anchor:GetAttribute("Chambers") or 1)
			local ready = a.ready and a.ready.Name == string.format("L%02d", plan.level) and a.ready
			local ok, model = pcall(assemble, anchor, plan, ready)
			if not ok then
				if current() then
					warn(model)
					a.retry = math.min((a.retry or 1) * 2, 60)
					task.delay(a.retry, function()
						if current() then
							refresh()
						end
					end)
				end
				return
			end
			if not current() then
				model:Destroy()
				return
			end
			local old = a.model
			a.model = model
			a.retry = nil
			a.update = fx(anchor, model, plan)
			model.Parent = anchor
			if old then
				old.Name = "RetiringFence"
				-- Give the renderer time to submit the new meshes before retiring the old batch.
				game:GetService("Debris"):AddItem(old, 0.12)
			end
			warmNext()
		end)
	end
	for _, key in { "Slots", "Chambers" } do
		table.insert(a.links, anchor:GetAttributeChangedSignal(key):Connect(refresh))
	end
	refresh()
end

return function()
	tags:GetInstanceAddedSignal("HabitatFence"):Connect(watch)
	tags:GetInstanceRemovedSignal("HabitatFence"):Connect(unwatch)
	for _, anchor in tags:GetTagged("HabitatFence") do
		watch(anchor)
	end
	local elapsed = 0
	game:GetService("RunService").Heartbeat:Connect(function(dt)
		elapsed += dt
		if elapsed < 1 / 30 or not workspace.CurrentCamera then
			return
		end
		elapsed = 0
		local eye = workspace.CurrentCamera.CFrame.Position
		local now = workspace:GetServerTimeNow()
		for anchor, a in active do
			local near = (eye - anchor.Position).Magnitude < 125
			if a.update and (near or a.near ~= near) then
				a.update(now, if near then script.Parent:GetAttribute("Graphics") or 3 else 0)
				a.near = near
			end
		end
	end)
end
