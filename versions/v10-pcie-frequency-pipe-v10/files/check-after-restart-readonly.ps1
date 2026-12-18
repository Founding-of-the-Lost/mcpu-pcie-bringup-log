$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
Get-CimInstance Win32_OperatingSystem | Select-Object LastBootUpTime | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "frequency-post-restart-$stamp-boot.json")
$devices=@(Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -match '^PCI\\VEN_10EE'} | Select-Object Status,FriendlyName,InstanceId)
ConvertTo-Json -InputObject $devices | Set-Content -LiteralPath (Join-Path $root "frequency-post-restart-$stamp-pnp.json")
if(-not(Get-Process -Name hw_server -ErrorAction SilentlyContinue)){
 Start-Process -FilePath 'C:\AMDDesignTools\2025.2\Vivado\bin\hw_server.bat' -ArgumentList @('-s','tcp::3121') -WindowStyle Hidden
 Start-Sleep -Seconds 2
}
$log=Join-Path $root "frequency-post-restart-$stamp.log"
& 'C:\AMDDesignTools\2025.2\Vivado\bin\xsdb.bat' (Join-Path $root 'tools\read-frequency.tcl') *> $log
if($LASTEXITCODE -ne 0){throw 'Read failed; no programming or recovery attempted'}
& 'C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe' (Join-Path $root 'tools\decode-frequency.py') $log (Join-Path $root "frequency-post-restart-$stamp.json")
if($LASTEXITCODE -ne 0){throw 'History identity/layout validation failed; no programming attempted'}
