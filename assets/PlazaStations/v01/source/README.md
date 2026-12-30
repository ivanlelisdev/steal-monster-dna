# Trails sneaker approval study
From project root in PowerShell with Blood 0.0.28 installed in LocalAppData and bpy 4.3 in monsterbpy, run in a separate Python process.

    $env:PYTHONPATH="$env:TEMP/monsterbpy"
    py -3.11 assets/PlazaStations/v01/source/shoe.py

Regenerates Wing.blend and three transparent review PNGs. Copy manual changes first. Comparison sheet is separate. Scale assumes 0.28 m per stud and 19 stud base. Reference projection uses 519 px per base. Back and depth inferred. Approval stage only. UV, GLB and roof fit pending.
