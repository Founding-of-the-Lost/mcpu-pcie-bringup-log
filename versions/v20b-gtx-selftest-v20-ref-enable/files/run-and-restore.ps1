$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$vivado='C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat'
$py='C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe'
$q=Get-Content (Join-Path $root 'QUALIFICATION.json') -Raw | ConvertFrom-Json
if(-not $q.pass -or (Get-FileHash (Join-Path $root 'candidate.bit')).Hash.ToLowerInvariant() -ne $q.candidate_sha256){throw 'Candidate gate'}
if((Get-FileHash (Join-Path $root 'rollback-v16.bit')).Hash.ToLowerInvariant() -ne '3a8e3cd42a86a25ab46cabf214dfb45d2de952dfb126662b068e8df076e6b37e'){throw 'Rollback gate'}
$r=[ordered]@{started_utc=[DateTime]::UtcNow.ToString('o');candidate_sha256=$q.candidate_sha256;scope='Independent internal PRBS test, not PCIe link';loaded=$false;collection_valid=$false;internal_prbs_pass=$false;restored_v16=$false;flash_written=$false;host_restarted=$false}
$receipt=Join-Path $root 'PHYSICAL-REFENABLE.json'
try{
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'load-volatile.tcl') *> (Join-Path $root 'load-v20.log')
 if($LASTEXITCODE -ne 0 -or -not(Select-String -LiteralPath (Join-Path $root 'load-v20.log') -SimpleMatch -Pattern 'SELFTEST_V20_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' -Quiet)){throw 'Load did not pass'}
 $r.loaded=$true
 & 'C:\AMDDesignTools\2025.2\Vivado\bin\xsdb.bat' (Join-Path $root 'tools\read-prbs.tcl') *> (Join-Path $root 'prbs-read.log')
 if($LASTEXITCODE -ne 0){throw 'JTAG read failed'}
 & $py (Join-Path $root 'tools\decode-prbs.py') (Join-Path $root 'prbs-read.log') (Join-Path $root 'prbs-read.json')
 if($LASTEXITCODE -ne 0){throw 'Decode failed'}
 $j=Get-Content (Join-Path $root 'prbs-read.json') -Raw | ConvertFrom-Json
 if($j.frames.Count -ne 12 -or $j.invalid_frames.Count -ne 0 -or -not $j.system_progress_observed){throw 'Packet/heartbeat validation failed'}
 $r.collection_valid=$true;$r.internal_prbs_pass=$j.all_records_internal_prbs_pass;$r.last_frame=$j.frames[-1]
 & 'C:\AMDDesignTools\2025.2\Vivado\bin\xsdb.bat' (Join-Path $root 'tools\read-refmon.tcl') *> (Join-Path $root 'refmon-read.log')
 if($LASTEXITCODE -ne 0){throw 'Reference monitor JTAG read failed'}
 & $py (Join-Path $root 'tools\decode-refmon.py') (Join-Path $root 'refmon-read.log') (Join-Path $root 'refmon-read.json')
 if($LASTEXITCODE -ne 0){throw 'Reference monitor decode failed'}
 $aux=Get-Content (Join-Path $root 'refmon-read.json') -Raw | ConvertFrom-Json
 if($aux.frames.Count -ne 12 -or $aux.invalid_frames.Count -ne 0 -or -not $aux.system_progress_observed){throw 'Reference monitor packet validation failed'}
 $r['reference_monitor_collection_valid']=$true;$r['last_reference_monitor']=$aux.frames[-1]

}catch{$r.error=$_.Exception.Message}
finally{
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'restore-v16.tcl') *> (Join-Path $root 'restore-v16.log')
 $r.restored_v16=($LASTEXITCODE -eq 0 -and (Select-String -LiteralPath (Join-Path $root 'restore-v16.log') -SimpleMatch -Pattern 'RESTORED_V16_VOLATILE_PASS' -Quiet))
 $r.finished_utc=[DateTime]::UtcNow.ToString('o');$r | ConvertTo-Json -Depth 12 | Set-Content $receipt
}
$r | ConvertTo-Json -Depth 12
if(-not $r.restored_v16){throw 'Restoration requires inspection'}

