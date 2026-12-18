$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$python='C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe'
$xsdb='C:\AMDDesignTools\2025.2\Vivado\bin\xsdb.bat'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
Get-CimInstance Win32_OperatingSystem | Select-Object LastBootUpTime | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "post-restart-$stamp-boot.json")
@(Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -match '^PCI\\VEN_10EE'} | Select-Object Status,FriendlyName,InstanceId) | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "post-restart-$stamp-pnp.json")
if(-not(Get-Process -Name hw_server -ErrorAction SilentlyContinue)) {
 Start-Process -FilePath 'C:\AMDDesignTools\2025.2\Vivado\bin\hw_server.bat' -ArgumentList @('-s','tcp::3121') -WindowStyle Hidden
 Start-Sleep -Seconds 2
}
$raw=Join-Path $root "post-restart-$stamp-status.log"
& $xsdb (Join-Path $root 'read-txout.tcl') *> $raw
if($LASTEXITCODE -ne 0){throw 'JTAG status read failed; no programming/recovery attempted'}
& $python (Join-Path $root 'decode-txout.py') $raw (Join-Path $root "post-restart-$stamp-status.json")
if($LASTEXITCODE -ne 0){throw 'Diagnostic identity/layout validation failed; no programming attempted'}
