$ErrorActionPreference='Stop'
$root='C:\Users\<user>\AppData\Local\Temp\mcpu-refclock-scan-fabric-v2'
$baseline=Join-Path $root 'baseline'
$restore='C:\Users\<user>\AppData\Local\Temp\mcpu-pcie-refclk-fabric-v14'
$vivado='C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat'
$q=Get-Content -Raw -LiteralPath (Join-Path $root 'QUALIFICATION.json') | ConvertFrom-Json
if(-not $q.pass){throw 'Scanner qualification failed'}
$receipt=[ordered]@{scope='Input-only original/corrected clock-buffer comparison, followed by v14 restoration; not PCIe link success';started_utc=(Get-Date).ToUniversalTime().ToString('o');boot_before=(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime().ToString('o');cases=@();running_image='v14';restored_v14=$false;flash_written=$false;host_restarted=$false}
$receiptPath=Join-Path $root 'PHYSICAL-AB-COMPARISON.json'
function Save-Receipt {$receipt | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $receiptPath}
function Load-Image([string]$dir,[string]$hash,[string]$marker,[string]$logname){
 if((Get-FileHash -LiteralPath (Join-Path $dir 'candidate.bit') -Algorithm SHA256).Hash.ToLower() -ne $hash){throw "Image hash mismatch: $dir"}
 $log=Join-Path $dir $logname
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $dir 'load-volatile.tcl') *> $log
 if($LASTEXITCODE -ne 0 -or -not(Select-String -LiteralPath $log -SimpleMatch -Pattern $marker -Quiet)){throw "Programming/status check failed: $log"}
}
function Read-Scan([string]$label){
 $log=Join-Path $root ($label+'-scan.log');$out=Join-Path $root ($label+'-scan.json')
 & 'C:\AMDDesignTools\2025.2\Vivado\bin\xsdb.bat' (Join-Path $root 'read-scan.tcl') *> $log
 if($LASTEXITCODE -ne 0){throw 'Scanner JTAG read failed'}
 & 'C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe' (Join-Path $root 'decode-scan.py') $log $out | Out-Null
 if($LASTEXITCODE -ne 0){throw 'Scanner packet validation failed'}
 $data=Get-Content -Raw -LiteralPath $out | ConvertFrom-Json
 if($data.frames.Count -ne 20 -or $data.invalid_frames.Count -ne 0 -or $data.system_progress_steps -eq 0){throw 'Require20valid/0invalidscannerframes and system heartbeat'}
 $receipt.cases+=@{name=$label;valid_frames=20;invalid_frames=0;channels=$data.channels;system_steps=$data.system_progress_steps}
 Save-Receipt
 Write-Output ($label+'_ACTIVE_CHANNELS='+(@($data.channels | Where-Object {$_.progress_observed} | Select-Object index,pins,nominal_mhz_estimate_from_progress) | ConvertTo-Json -Compress -Depth 4))
}
$backup='<NAS>\backups\before-refscan-ab-20261104'
New-Item -ItemType Directory -Path $backup -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $restore 'candidate.bit') -Destination (Join-Path $backup 'v14-rollback.bit')
if((Get-FileHash -LiteralPath (Join-Path $backup 'v14-rollback.bit') -Algorithm SHA256).Hash.ToLower() -ne '071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15'){throw 'Restore backup mismatch'}
Save-Receipt
try{
 Load-Image $baseline 'b07c2c026eaa17ba0179f3cd6adc72b6de1097ed14f3f57d3b6be7b3217dc440' 'REFSCAN_BASELINE_V1_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' 'load-baseline.log'
 $receipt.running_image='original-input-scanner';Save-Receipt;Read-Scan 'original'
 Load-Image $root 'd4da745e2528d2f748c123a6fab02101e3af06280ff8c078d3950799d8aa3bbb' 'REFSCAN_FABRIC_V2_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' 'load-fixed.log'
 $receipt.running_image='corrected-input-scanner';Save-Receipt;Read-Scan 'corrected'
 $old=@($receipt.cases[0].channels | Where-Object {$_.progress_observed});$new=@($receipt.cases[1].channels | Where-Object {$_.progress_observed})
 $receipt.original_live_channels=$old.Count;$receipt.corrected_live_channels=$new.Count
 $receipt.buffer_repair_demonstrated=($old.Count -eq 0 -and $new.Count -gt 0)
 $receipt.comparison_executed=$true
}catch{$receipt.error=$_.Exception.Message;Save-Receipt}
finally{
 try{
  Load-Image $restore '071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15' 'REFCLK_FABRIC_V14_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' 'restore-after-scanner.log'
  $receipt.running_image='v14';$receipt.restored_v14=$true;Save-Receipt
  & (Join-Path $restore 'check-after-restart-readonly.ps1') | Out-Host
  $receipt.restore_read_success=$true
 }catch{$receipt.restore_error=$_.Exception.Message;$receipt.restore_read_success=$false}
 $receipt.boot_after=(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime().ToString('o')
 $receipt.same_windows_boot=($receipt.boot_before -eq $receipt.boot_after)
 $receipt.finished_utc=(Get-Date).ToUniversalTime().ToString('o');Save-Receipt
}
if($receipt.error -or -not $receipt.restored_v14 -or -not $receipt.restore_read_success){throw 'Clock scanner comparison/restoration did not complete; see PHYSICAL-AB-COMPARISON.json'}
Write-Output ('COMPARISON_COMPLETE_BUFFER_REPAIR_DEMONSTRATED='+$receipt.buffer_repair_demonstrated)
Write-Output 'V14_RESTORED_AND_READ_VALIDATED'
