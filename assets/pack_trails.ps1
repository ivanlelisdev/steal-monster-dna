# Pack the approved cards and companion sprite sheet into RGBA for EditableImage.
Add-Type -AssemblyName System.Drawing
$folder = Join-Path $PSScriptRoot '../client/TrailArt'
New-Item -ItemType Directory -Force $folder | Out-Null
foreach ($i in @(1..10) + @('Header')) {
    $w=224
    $h=196
    if ($i -eq 'Header') {
        $w=640
        $h=58
        $source = [Drawing.Image]::FromFile("$PSScriptRoot/SprintCards.png")
        $rect = [Drawing.Rectangle]::new(84,58,1370,124)
    } elseif ($i -in 4,5,6) {
        $source = [Drawing.Image]::FromFile("$PSScriptRoot/SprintCards.png")
        $rect = [Drawing.Rectangle]::new((257+403*($i-4)),316,352,307)
    } else {
        $source = [Drawing.Image]::FromFile("$PSScriptRoot/SprintAtlas.png")
        $slot = if ($i -le 3) { $i-1 } else { $i-4 }
        $tile=[int]($source.Width/3)
        $rect = [Drawing.Rectangle]::new((3+$tile*($slot%3)),(3+$tile*[math]::Floor($slot/3)),($tile-6),($tile-6))
    }
    $bitmap = [Drawing.Bitmap]::new($w,$h)
    $g = [Drawing.Graphics]::FromImage($bitmap)
    $g.InterpolationMode = 'HighQualityBicubic'
    $dest = [Drawing.Rectangle]::new(0,0,$w,$h)

    $g.DrawImage($source,$dest,$rect,[Drawing.GraphicsUnit]::Pixel)
    $source.Dispose()
    $g.Dispose()
    $data=$bitmap.LockBits($dest,'ReadOnly','Format32bppArgb')
    $bytes=[byte[]]::new($w*$h*4)
    [Runtime.InteropServices.Marshal]::Copy($data.Scan0,$bytes,0,$bytes.Length)
    $bitmap.UnlockBits($data)
    $bitmap.Dispose()
    for ($n=0;$n -lt $bytes.Length;$n+=4) {
        $red=$bytes[$n+2]
        $bytes[$n+2]=$bytes[$n]
        $bytes[$n]=$red
    }
    [IO.File]::WriteAllText((Join-Path $folder "$i.txt"),[Convert]::ToBase64String($bytes))
}
