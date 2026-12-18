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
$parts=@(@{kind='rx';reader='read-rx.tcl';decoder='decode-rx-diagnostic.py'},@{kind='oob';reader='read-oob.tcl';decoder='decode-oob.py'},@{kind='frequency';reader='read-frequency.tcl';decoder='decode-frequency.py'})
foreach($part in $parts){
 $kind=$part.kind
 $log=Join-Path $root "collection-$stamp-$kind.log"
 $result=Join-Path $root "collection-$stamp-$kind.json"
 & 'C:\AMDDesignTools\2025.2\Vivado\bin\xsdb.bat' (Join-Path $root ('tools\'+$part.reader)) *> $log
 if($LASTEXITCODE -ne 0){throw "JTAG read failed for $kind"}
 & 'C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe' (Join-Path $root ('tools\'+$part.decoder)) $log $result | Out-Null
 if($LASTEXITCODE -ne 0){throw "Packet identity/layout check failed for $kind"}
 $decoded=Get-Content -Raw -LiteralPath $result | ConvertFrom-Json
 if($decoded.frames.Count -ne 12 -or $decoded.invalid_frames.Count -ne 0){throw "Require twelve valid and zero invalid frames for $kind"}
}
@{scope='Three-channel read-only collection and packet validation; not PCIe link success';pass=$true;stamp=$stamp} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "collection-$stamp-receipt.json")
Write-Output "READ_ONLY_COLLECTION_COMPLETE=$stamp"
