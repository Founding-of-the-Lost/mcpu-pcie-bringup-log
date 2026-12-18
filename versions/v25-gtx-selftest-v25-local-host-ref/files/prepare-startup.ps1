$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$vivado='C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat'
$py='C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe'
$q=Get-Content -LiteralPath (Join-Path $root 'QUALIFICATION.json') -Raw | ConvertFrom-Json
if(-not $q.pass -or (Get-FileHash -LiteralPath (Join-Path $root 'candidate.bit')).Hash.ToLowerInvariant() -ne $q.candidate_sha256){throw 'Candidate gate'}
if((Get-FileHash -LiteralPath (Join-Path $root 'rollback-v24.bit')).Hash.ToLowerInvariant() -ne '3125fde53fdf6dd0041d825625143de3bf722dc950379ea3798d780da2c4183e'){throw 'Rollback gate'}
& $py (Join-Path $root 'tests\test-decoder.py')
if($LASTEXITCODE -ne 0){throw 'Decoder preflight failed'}
$r=[ordered]@{started_utc=[DateTime]::UtcNow.ToString('o');candidate_sha256=$q.candidate_sha256;loaded=$false;collection_valid=$false;ready_for_user_restart=$false;restored_v24=$false;flash_written=$false;host_restarted=$false;scope='V25 local host-reference internal PCS PRBS diagnostic, not PCIe endpoint'}
try{
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'load-volatile.tcl') *> (Join-Path $root 'load-v25.log')
 if($LASTEXITCODE -ne 0 -or -not(Select-String -LiteralPath (Join-Path $root 'load-v25.log') -SimpleMatch -Pattern 'SELFTEST_V25_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' -Quiet)){throw 'V25 load failed'}
 $r.loaded=$true
 & (Join-Path $root 'collect-readonly.ps1') | Out-Host
 $file=Get-ChildItem -LiteralPath $root -Filter 'read-*-receipt.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
 if(-not $file){throw 'Collection receipt missing'}
 $j=Get-Content -LiteralPath $file.FullName -Raw | ConvertFrom-Json
 if(-not $j.collection_valid){throw 'Collection invalid'}
 $r.collection_valid=$true;$r.initial_collection=$j.stamp;$r.last_frame=$j.last_frame
 $entry='MCPU_V25_ReadOnlyStartup'
 $cmd='powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "'+(Join-Path $root 'auto-read-on-login.ps1')+'"'
 New-ItemProperty -LiteralPath 'HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce' -Name $entry -Value $cmd -PropertyType String -Force | Out-Null
 if((Get-ItemPropertyValue -LiteralPath 'HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce' -Name $entry) -ne $cmd){throw 'Startup registration failed'}
 $r.ready_for_user_restart=$true
}catch{
 $r.error=$_.Exception.Message
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'restore-v24.tcl') *> (Join-Path $root 'restore-v24.log')
 $r.restored_v24=($LASTEXITCODE -eq 0 -and (Select-String -LiteralPath (Join-Path $root 'restore-v24.log') -SimpleMatch -Pattern 'RESTORED_V24_VOLATILE_PASS' -Quiet))
}finally{
 $r.finished_utc=[DateTime]::UtcNow.ToString('o');$r | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $root 'STARTUP-READY.json')
}
$r | ConvertTo-Json -Depth 12
if(-not $r.ready_for_user_restart){throw 'V25 failed; inspect restoration receipt'}
