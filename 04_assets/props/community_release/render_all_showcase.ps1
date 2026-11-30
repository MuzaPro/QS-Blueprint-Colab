# Renders every showcase still for both community-release assets (Cycles GPU, OptiX).
# GPU budget: render_showcase.py caps each still at 60 s and cools down 30 s between stills;
# a further 30 s pause separates the two assets. Never saves the .blend files.
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$assets = @('Superconducting_Quantum_Computer', 'Neutral_Atom_Quantum_Computer')
$i = 0
foreach ($a in $assets) {
    if ($i -gt 0) { Write-Host 'cool-down 30 s between assets'; Start-Sleep -Seconds 30 }
    $i++
    Write-Host "=== $a ==="
    & $blender -b --factory-startup (Join-Path $here "$a\$a.blend") --python (Join-Path $here 'render_showcase.py') -- final 2>&1 |
        Where-Object { $_ -match '\[showcase\]|Error|Traceback' }
}
Write-Host 'ALL SHOWCASE RENDERS DONE'
