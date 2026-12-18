$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
if(-not(Get-Process -Name hw_server -ErrorAction SilentlyContinue)){Start-Process -FilePath 'C:\AMDDesignTools\2025.2\Vivado\bin\hw_server.bat' -ArgumentList @('-s','tcp::3121') -WindowStyle Hidden;Start-Sleep -Seconds 2}
Get-CimInstance Win32_OperatingSystem | Select-Object LastBootUpTime | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "read-$stamp-boot.json")
& 'C:\AMDDesignTools\2025.2\Vivado\bin\xsdb.bat' (Join-Path $root 'tools\read-prbs.tcl') *> (Join-Path $root "read-$stamp.log")
if($LASTEXITCODE -ne 0){throw 'Read failed'}
& 'C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe' (Join-Path $root 'tools\decode-prbs.py') (Join-Path $root "read-$stamp.log") (Join-Path $root "read-$stamp.json")
if($LASTEXITCODE -ne 0){throw 'Decode failed'}
$j=Get-Content -LiteralPath (Join-Path $root "read-$stamp.json") -Raw | ConvertFrom-Json
if($j.frames.Count -ne 12 -or $j.invalid_frames.Count -ne 0 -or -not $j.system_progress_observed){throw 'Require12valid/0invalid and heartbeat'}
@{collection_valid=$true;stamp=$stamp;programmed=$false;scope='Read-only V25 retained PRBS state; not PCIe link';last_frame=$j.frames[-1]} | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $root "read-$stamp-receipt.json")
Write-Output "READ_ONLY_COLLECTION_COMPLETE=$stamp"
