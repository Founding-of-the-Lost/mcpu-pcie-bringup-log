$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
Get-CimInstance Win32_OperatingSystem | Select-Object LastBootUpTime | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "collection-$stamp-boot.json")
$devices=@(Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -match '^PCI\\VEN_10EE'} | Select-Object Status,FriendlyName,InstanceId)
ConvertTo-Json -InputObject $devices | Set-Content -LiteralPath (Join-Path $root "collection-$stamp-pnp.json")
if(-not(Get-Process -Name hw_server -ErrorAction SilentlyContinue)){
 Start-Process -FilePath 'C:\AMDDesignTools\2025.2\Vivado\bin\hw_server.bat' -ArgumentList @('-s','tcp::3121') -WindowStyle Hidden
 Start-Sleep -Seconds 2
}
$parts=@(@{kind='x4';reader='read-x4.tcl';decoder='decode-x4.py'},@{kind='rx';reader='read-rx.tcl';decoder='decode-rx-diagnostic.py'},@{kind='oob';reader='read-oob.tcl';decoder='decode-oob.py'},@{kind='frequency';reader='read-frequency.tcl';decoder='decode-frequency.py'})
foreach($part in $parts){
 $kind=$part.kind;$log=Join-Path $root "collection-$stamp-$kind.log";$output=Join-Path $root "collection-$stamp-$kind.json"
 & 'C:\AMDDesignTools\2025.2\Vivado\bin\xsdb.bat' (Join-Path $root ('tools\'+$part.reader)) *> $log
 if($LASTEXITCODE -ne 0){throw "Read failed for $kind"}
 & 'C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe' (Join-Path $root ('tools\'+$part.decoder)) $log $output | Out-Null
 if($LASTEXITCODE -ne 0){throw "Decode failed for $kind"}
 $decoded=Get-Content -LiteralPath $output -Raw | ConvertFrom-Json
 if($decoded.frames.Count -ne 12 -or $decoded.invalid_frames.Count -ne 0 -or -not $decoded.system_progress_observed){throw "Require12valid/0invalid and heartbeat for $kind"}
}
@{pass=$true;stamp=$stamp;scope='Read-only four-channel collection and digital identity validation, not PCIe link success';programmed=$false} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "collection-$stamp-receipt.json")
Write-Output "READ_ONLY_COLLECTION_COMPLETE=$stamp"
