$ErrorActionPreference='Stop'
$actual='C:\Users\<user>\AppData\Local\Temp\mcpu-pcie-rx-diagnostic-v13'
$control='C:\Users\<user>\AppData\Local\Temp\mcpu-pcie-rx-control-v13'
$old='C:\Users\<user>\AppData\Local\Temp\mcpu-pcie-oob-free50-v12'
$vivado='C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat'
$receipt=[ordered]@{scope='Physical instrumentation positive control and actual-image validation; not PCIe link success';started_utc=(Get-Date).ToUniversalTime().ToString('o');pass=$false;phases=@();running_image='v12';flash_written=$false;host_restarted=$false}
$receiptPath=Join-Path $actual 'PHYSICAL-CONTROL-AND-ACTUAL.json'
function Save-Receipt {$receipt | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $receiptPath}
function Load-Image([string]$root,[string]$marker,[string]$logname){
 $q=Get-Content -Raw -LiteralPath (Join-Path $root 'QUALIFICATION.json') | ConvertFrom-Json
 if(-not $q.pass){throw 'Offline qualification failed'}
 $hash=(Get-FileHash -LiteralPath (Join-Path $root 'candidate.bit') -Algorithm SHA256).Hash.ToLower()
 if($hash -ne $q.candidate_sha256){throw 'Candidate hash differs from qualification'}
 $log=Join-Path $root $logname
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'load-volatile.tcl') *> $log
 if($LASTEXITCODE -ne 0 -or -not(Select-String -LiteralPath $log -SimpleMatch -Pattern $marker -Quiet)){throw "Programming/status check failed: $log"}
}
function Collect-Image([string]$root){
 & (Join-Path $root 'check-after-restart-readonly.ps1') | Out-Host
 $file=Get-ChildItem -LiteralPath $root -Filter 'collection-*-receipt.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
 if(-not $file){throw 'No collection receipt'}
 $stamp=(Get-Content -Raw -LiteralPath $file.FullName | ConvertFrom-Json).stamp
 return @{stamp=$stamp;rx=(Get-Content -Raw -LiteralPath (Join-Path $root "collection-$stamp-rx.json")|ConvertFrom-Json);frequency=(Get-Content -Raw -LiteralPath (Join-Path $root "collection-$stamp-frequency.json")|ConvertFrom-Json);oob=(Get-Content -Raw -LiteralPath (Join-Path $root "collection-$stamp-oob.json")|ConvertFrom-Json)}
}
$backup='<NAS>\backups\before-rx-v13-hardware-20261104'
New-Item -ItemType Directory -Path $backup -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $old 'candidate.bit') -Destination (Join-Path $backup 'running-v12.bit')
Copy-Item -LiteralPath (Join-Path $actual 'CONTROLLED-LOAD-PREFLIGHT.json') -Destination (Join-Path $backup 'CONTROLLED-LOAD-PREFLIGHT.json')
if((Get-FileHash -LiteralPath (Join-Path $backup 'running-v12.bit') -Algorithm SHA256).Hash.ToLower() -ne 'b1699ac77ccb2aa3a4077ae21c15a8f2068f01b20f2093252d28bad5acb23059'){throw 'Rollback backup mismatch'}
Save-Receipt
try{
 Load-Image $control 'RX_KNOWN50_CONTROL_V13_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' 'load-control.log'
 $receipt.running_image='v13-known50-control';Save-Receipt
 $test=Collect-Image $control
 $last=$test.rx.frames[-1]
 if(-not $test.rx.system_progress_observed -or $last.direct_ref_max_count_per_ms -lt 49500 -or $last.direct_ref_max_count_per_ms -gt 50100 -or $last.direct_ref_last_nonzero_count_per_ms -lt 49500 -or $last.direct_ref_last_nonzero_count_per_ms -gt 50100 -or $last.direct_ref_50mhz_windows -lt 1){throw 'Known50 hardware control failed'}
 $receipt.phases+=@{name='Known50 positive control';pass=$true;collection=$test.stamp;user4_valid=$test.rx.frames.Count;user3_valid=$test.oob.frames.Count;user2_valid=$test.frequency.frames.Count;ref_max=$last.direct_ref_max_count_per_ms;ref_last=$last.direct_ref_last_nonzero_count_per_ms;ref_50windows=$last.direct_ref_50mhz_windows}
 Save-Receipt
 Write-Output ('KNOWN50_CONTROL_PASS='+$last.direct_ref_last_nonzero_count_per_ms)
 Load-Image $actual 'RX_DIAGNOSTIC_V13_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' 'load-actual.log'
 $receipt.running_image='v13-actual';Save-Receipt
 $test=Collect-Image $actual
 if(-not $test.rx.system_progress_observed -or -not $test.rx.frames[-1].loss_detector_clock_enabled_config){throw 'Actual packet/heartbeat validation failed'}
 $receipt.phases+=@{name='Actual receiver diagnostic';pass=$true;collection=$test.stamp;user4_valid=$test.rx.frames.Count;user3_valid=$test.oob.frames.Count;user2_valid=$test.frequency.frames.Count;last_rx=$test.rx.frames[-1];last_frequency_flags=$test.frequency.frames[-1].flags;last_frequency=$test.frequency.frames[-1].frequency}
 $receipt.pass=$true
 Save-Receipt
 Write-Output 'ACTUAL_V13_INSTRUMENTATION_PASS_LINK_NOT_PROVEN'
}catch{
 $receipt.error=$_.Exception.Message
 $restoreLog=Join-Path $actual 'restore-v12-after-failure.log'
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $old 'load-free50.tcl') *> $restoreLog
 $receipt.running_image=if($LASTEXITCODE -eq 0 -and (Select-String -LiteralPath $restoreLog -SimpleMatch -Pattern 'OOB_FREE50_V12_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' -Quiet)){'v12-restored'}else{'Check restore log; image not assumed'}
 Save-Receipt
 throw $receipt.error
}finally{
 $receipt.finished_utc=(Get-Date).ToUniversalTime().ToString('o');Save-Receipt
}
