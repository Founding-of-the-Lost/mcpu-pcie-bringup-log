$ErrorActionPreference='Stop'
$root='C:\Users\<user>\AppData\Local\Temp\mcpu-pcie-refclk-fabric-v14'
$old='C:\Users\<user>\AppData\Local\Temp\mcpu-pcie-rx-diagnostic-v13'
$vivado='C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat'
$q=Get-Content -Raw -LiteralPath (Join-Path $root 'QUALIFICATION.json') | ConvertFrom-Json
$a=Get-Content -Raw -LiteralPath (Join-Path $root 'artifacts\SINGLE-FEATURE-BIT-AUDIT.json') | ConvertFrom-Json
if(-not $q.pass -or -not $a.pass -or $a.serialized_non_ecc_changed_bits -ne 1){throw 'Preload qualification failed'}
if((Get-FileHash -LiteralPath (Join-Path $root 'candidate.bit') -Algorithm SHA256).Hash.ToLower() -ne '071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15'){throw 'Candidate hash mismatch'}
if((Get-FileHash -LiteralPath (Join-Path $root 'rollback-deployed.bit') -Algorithm SHA256).Hash.ToLower() -ne 'fed1ccfc3cb0ac25e7c4e98930f4a740bd9ecd097f802e6f3718598db41f7128'){throw 'Rollback hash mismatch'}
$backup='<NAS>\backups\before-refclk-v14-20261104'
New-Item -ItemType Directory -Path $backup -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $root 'rollback-deployed.bit') -Destination (Join-Path $backup 'v13-rollback.bit')
Copy-Item -LiteralPath (Join-Path $root 'artifacts\SINGLE-FEATURE-BIT-AUDIT.json') -Destination (Join-Path $backup 'SINGLE-FEATURE-BIT-AUDIT.json')
if((Get-FileHash -LiteralPath (Join-Path $backup 'v13-rollback.bit') -Algorithm SHA256).Hash.ToLower() -ne 'fed1ccfc3cb0ac25e7c4e98930f4a740bd9ecd097f802e6f3718598db41f7128'){throw 'Backup mismatch'}
$receipt=[ordered]@{scope='Physical one-bit clock-buffer correction experiment; no assumed link success';started_utc=(Get-Date).ToUniversalTime().ToString('o');pass=$false;running_image='v13';flash_written=$false;host_restarted=$false}
$receiptPath=Join-Path $root 'PHYSICAL-V14.json'
function Save-Receipt {$receipt | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $receiptPath}
Save-Receipt
try{
 $log=Join-Path $root 'load-v14.log'
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'load-volatile.tcl') *> $log
 if($LASTEXITCODE -ne 0 -or -not(Select-String -LiteralPath $log -SimpleMatch -Pattern 'REFCLK_FABRIC_V14_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' -Quiet)){throw 'Volatile load/status check failed'}
 $receipt.running_image='v14';Save-Receipt
 & (Join-Path $root 'check-after-restart-readonly.ps1') | Out-Host
 $file=Get-ChildItem -LiteralPath $root -Filter 'collection-*-receipt.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
 if(-not $file){throw 'Collection receipt missing'}
 $stamp=(Get-Content -Raw -LiteralPath $file.FullName | ConvertFrom-Json).stamp
 $rx=Get-Content -Raw -LiteralPath (Join-Path $root "collection-$stamp-rx.json") | ConvertFrom-Json
 $freq=Get-Content -Raw -LiteralPath (Join-Path $root "collection-$stamp-frequency.json") | ConvertFrom-Json
 if(-not $rx.system_progress_observed){throw 'System heartbeat not advancing'}
 $receipt.collection=$stamp;$receipt.last_rx=$rx.frames[-1];$receipt.last_frequency=$freq.frames[-1];$receipt.pass=$true
 Save-Receipt
 Write-Output 'V14_LOADED_AND_READ_VALIDATED'
 Write-Output ('DIRECT_REF_MAX='+$receipt.last_rx.direct_ref_max_count_per_ms)
 Write-Output ('DIRECT_REF_LAST='+$receipt.last_rx.direct_ref_last_nonzero_count_per_ms)
 Write-Output ('CPLL_REFCLK_LOST='+$receipt.last_rx.cpll_lost_current.refclk_lost)
 Write-Output ('LINK_UP='+$receipt.last_frequency.flags.link_up)
}catch{
 $receipt.error=$_.Exception.Message
 $log=Join-Path $root 'restore-v13-after-failure.log'
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $old 'load-volatile.tcl') *> $log
 $receipt.running_image=if($LASTEXITCODE -eq 0 -and (Select-String -LiteralPath $log -SimpleMatch -Pattern 'RX_DIAGNOSTIC_V13_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' -Quiet)){'v13-restored'}else{'Check restoration log; image not assumed'}
 Save-Receipt;throw $receipt.error
}finally{$receipt.finished_utc=(Get-Date).ToUniversalTime().ToString('o');Save-Receipt}
