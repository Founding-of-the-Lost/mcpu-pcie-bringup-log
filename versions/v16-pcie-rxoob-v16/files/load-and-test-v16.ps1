$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
& 'C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe' (Join-Path $root 'preflight-decoders.py')
if($LASTEXITCODE -ne 0){throw 'Decoder dependency preflight failed before hardware access'}
$q=Get-Content -LiteralPath (Join-Path $root 'QUALIFICATION.json') -Raw | ConvertFrom-Json
if(-not $q.pass -or $q.non_ecc_bit_changes.Count -ne 4 -or $q.all_four_serialized_rxoob_cfg -ne 2){throw 'Controlled variant qualification missing'}
if((Get-FileHash -LiteralPath (Join-Path $root 'candidate.bit')).Hash.ToLowerInvariant() -ne $q.candidate_sha256){throw 'Candidate hash mismatch'}
if((Get-FileHash -LiteralPath (Join-Path $root 'rollback-v15.bit')).Hash.ToLowerInvariant() -ne $q.parent_sha256){throw 'Parent rollback hash mismatch'}
$receipt=[ordered]@{started_utc=[DateTime]::UtcNow.ToString('o');scope='Volatile Gen1x4 RXOOB_CFG2 diagnostic and packet validation, not assumed link success';pass=$false;running_image='previous-v15';candidate_sha256=$q.candidate_sha256;flash_written=$false;host_restarted=$false}
$rp=Join-Path $root 'PHYSICAL-V16.json'
function Save-Receipt {$receipt | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $rp}
Save-Receipt
$vivado='C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat';$log=Join-Path $root 'load-v16.log'
try{
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'load-volatile.tcl') *> $log
 if($LASTEXITCODE -ne 0 -or -not(Select-String -LiteralPath $log -SimpleMatch -Pattern 'RXOOB_V16_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' -Quiet)){throw 'Candidate load/status did not pass'}
 $receipt.running_image='v16';Save-Receipt
 & (Join-Path $root 'check-after-restart-readonly.ps1') | Out-Host
 $file=Get-ChildItem -LiteralPath $root -Filter 'collection-*-receipt.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
 if(-not $file){throw 'Collection receipt missing'}
 $j=Get-Content -LiteralPath $file.FullName -Raw | ConvertFrom-Json;if(-not $j.pass){throw 'Collection did not pass'}
 $stamp=$j.stamp;$x4=Get-Content -LiteralPath (Join-Path $root "collection-$stamp-x4.json") -Raw | ConvertFrom-Json;$f=Get-Content -LiteralPath (Join-Path $root "collection-$stamp-frequency.json") -Raw | ConvertFrom-Json
 $receipt.collection=$stamp;$receipt.last_x4=$x4.frames[-1];$receipt.last_frequency=$f.frames[-1];$receipt.pass=$true;Save-Receipt
 Write-Output 'V16_LOADED_AND_FOUR_CHANNELS_VALIDATED'
 Write-Output ('LINK_UP='+$f.frames[-1].flags.link_up)
}catch{
 $receipt.error=$_.Exception.Message
 if($receipt.running_image -eq 'v16'){
  & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'restore-v15.tcl') *> (Join-Path $root 'restore-v15-after-failure.log')
  $receipt.running_image=if($LASTEXITCODE -eq 0){'v15-restored'}else{'Restoration requires inspection'}
 }elseif(Test-Path -LiteralPath $log){
  if(Select-String -LiteralPath $log -SimpleMatch -Pattern 'DEPLOYED_VOLATILE_ROLLBACK_PASS' -Quiet){$receipt.running_image='v15-restored'}
 }
 Save-Receipt;throw $receipt.error
}finally{$receipt.finished_utc=[DateTime]::UtcNow.ToString('o');Save-Receipt}
