-- LabBelt is the training spawn, 4.2 studs above the base.
return function(position, belt, footprintOnly)
	local delta = position - belt
	local margin = footprintOnly and 1.65 or 1.3
	return math.abs(delta.X) < 4 + margin and math.abs(delta.Z) < 5.5 + margin
		and (footprintOnly or (delta.Y > -3.2 and delta.Y < 1.8))
end
