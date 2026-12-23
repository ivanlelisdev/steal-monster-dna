# Convert centered 1186 x 584 Studio captures into RGBA for EditableImage.
Add-Type -AssemblyName System.Drawing
$folder = Join-Path $PSScriptRoot '../client/TrailArt'
New-Item -ItemType Directory -Force $folder | Out-Null
foreach ($i in 1..10) {
    $source = [Drawing.Image]::FromFile("$PSScriptRoot/trails/$i.jpg")
    $bitmap = [Drawing.Bitmap]::new(256,224)
    $g = [Drawing.Graphics]::FromImage($bitmap)
    $g.InterpolationMode = 'HighQualityBicubic'
    $dest = [Drawing.Rectangle]::new(0,0,256,224)
    $rect = [Drawing.Rectangle]::new(335,0,516,584)
    $g.DrawImage($source,$dest,$rect,[Drawing.GraphicsUnit]::Pixel)
    $source.Dispose()
    $g.Dispose()
    $data=$bitmap.LockBits($dest,'ReadOnly','Format32bppArgb')
    $bytes=[byte[]]::new(256*224*4)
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
