local Route = if game
	then require(game.ReplicatedStorage:WaitForChild("Route"))
	else require("../skills/roblox-monster-route/scripts/Route")
return Route.new(140, 600, 5, 400)
