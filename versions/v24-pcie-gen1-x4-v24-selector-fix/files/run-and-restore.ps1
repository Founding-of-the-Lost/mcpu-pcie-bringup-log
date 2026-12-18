$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$vivado='C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat'
$py='C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe'
& 'C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe' (Join-Path $root 'preflight-decoders.py')
if($LASTEXITCODE -ne 0){throw 'Decoder preflight failed'}
$q=Get-Content (Join-Path $root 'QUALIFICATION.json') -Raw | ConvertFrom-Json
if(-not $q.pass -or (Get-FileHash (Join-Path $root 'candidate.bit')).Hash.ToLowerInvariant() -ne $q.candidate_sha256){throw 'Candidate gate'}
if((Get-FileHash (Join-Path $root 'rollback-v16.bit')).Hash.ToLowerInvariant() -ne '3a8e3cd42a86a25ab46cabf214dfb45d2de952dfb126662b068e8df076e6b37e'){throw 'Rollback gate'}
$r=[ordered]@{started_utc=[DateTime]::UtcNow.ToString('o');candidate_sha256=$q.candidate_sha256;scope='Temporary selector-preserving Gen1x4 endpoint test; link success requires measured evidence';loaded=$false;collection_valid=$false;restored_v16=$false;flash_written=$false;host_restarted=$false}
$receipt=Join-Path $root 'PHYSICAL-V24.json'
try{
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'load-volatile.tcl') *> (Join-Path $root 'load-v24.log')
 if($LASTEXITCODE -ne 0 -or -not(Select-String -LiteralPath (Join-Path $root 'load-v24.log') -SimpleMatch -Pattern 'SELFTEST_V24_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' -Quiet)){throw 'Load did not pass'}
 $r.loaded=$true
 & (Join-Path $root 'check-after-restart-readonly.ps1') | Out-Host
 $file=Get-ChildItem -LiteralPath $root -Filter 'collection-*-receipt.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
 if(-not $file){throw 'Missing collection receipt'}
 $j=Get-Content -LiteralPath $file.FullName -Raw | ConvertFrom-Json
 if(-not $j.pass){throw 'Collection failed'}
 $r.collection_valid=$true;$r.collection=$j.stamp
 foreach($kind in @('x4','frequency','rx','oob')){
  $data=Get-Content -LiteralPath (Join-Path $root ('collection-'+$j.stamp+'-'+$kind+'.json')) -Raw | ConvertFrom-Json
  $r['last_'+$kind]=$data.frames[-1]
 }
}catch{$r.error=$_.Exception.Message}
finally{
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'restore-v16.tcl') *> (Join-Path $root 'restore-v16.log')
 $r.restored_v16=($LASTEXITCODE -eq 0 -and (Select-String -LiteralPath (Join-Path $root 'restore-v16.log') -SimpleMatch -Pattern 'RESTORED_V16_VOLATILE_PASS' -Quiet))
 $r.finished_utc=[DateTime]::UtcNow.ToString('o');$r | ConvertTo-Json -Depth 12 | Set-Content $receipt
}
$r | ConvertTo-Json -Depth 12
if(-not $r.restored_v16){throw 'Restoration requires inspection'}

