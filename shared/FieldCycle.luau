-- Absolute time keeps stock valid across reconnects and server changes.
local Cycle = {day = 600, night = 30, slots = 20}
function Cycle.phase(now)
	local period = Cycle.day + Cycle.night
	local elapsed = now % period
	local closed = elapsed >= Cycle.day
	-- Roll tomorrow's stock at dusk, not again at dawn.
	return closed, math.floor(now / period) + (closed and 1 or 0),
		math.ceil((closed and period or Cycle.day) - elapsed)
end
return Cycle
