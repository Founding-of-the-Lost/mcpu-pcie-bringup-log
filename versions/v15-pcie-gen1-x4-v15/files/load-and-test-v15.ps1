$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
& 'C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe' (Join-Path $root 'preflight-decoders.py')
if($LASTEXITCODE -ne 0){throw 'Decoder dependency preflight failed before hardware access'}
$q=Get-Content -LiteralPath (Join-Path $root 'QUALIFICATION.json') -Raw | ConvertFrom-Json
$pad=Get-Content -LiteralPath (Join-Path $root 'artifacts\ALL-FOUR-LANE-PAD-CHAINS.json') -Raw | ConvertFrom-Json
$eq=Get-Content -LiteralPath (Join-Path $root 'tests\RX-COUNTER-EQUIVALENCE.json') -Raw | ConvertFrom-Json
$pkt=Get-Content -LiteralPath (Join-Path $root 'tests\DECODER-RTL-INTEROP.json') -Raw | ConvertFrom-Json
if(-not($q.pass -and $pad.pass -and $eq.pass -and $pkt.pass)){throw 'Missing qualification gate'}
if((Get-FileHash -LiteralPath (Join-Path $root 'candidate.bit') -Algorithm SHA256).Hash.ToLowerInvariant() -ne $q.candidate_sha256){throw 'Candidate hash mismatch'}
if((Get-FileHash -LiteralPath (Join-Path $root 'rollback-v14.bit') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15'){throw 'Rollback hash mismatch'}
$receipt=[ordered]@{started_utc=[DateTime]::UtcNow.ToString('o');scope='Volatile Gen1x4 connection diagnostic and packet validation, not assumed link success';pass=$false;running_image='previous-v14';candidate_sha256=$q.candidate_sha256;flash_written=$false;host_restarted=$false}
$rp=Join-Path $root 'PHYSICAL-V15.json'
function Save-Receipt {$receipt | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $rp}
Save-Receipt
$vivado='C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat';$log=Join-Path $root 'load-v15.log'
try{
 & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'load-volatile.tcl') *> $log
 if($LASTEXITCODE -ne 0 -or -not(Select-String -LiteralPath $log -SimpleMatch -Pattern 'GEN1_X4_V15_VOLATILE_LOAD_PASS_FLASH_UNCHANGED' -Quiet)){throw 'Candidate load/status did not pass'}
 $receipt.running_image='v15';Save-Receipt
 & (Join-Path $root 'check-after-restart-readonly.ps1') | Out-Host
 $file=Get-ChildItem -LiteralPath $root -Filter 'collection-*-receipt.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
 if(-not $file){throw 'Collection receipt missing'}
 $j=Get-Content -LiteralPath $file.FullName -Raw | ConvertFrom-Json;if(-not $j.pass){throw 'Collection did not pass'}
 $stamp=$j.stamp;$x4=Get-Content -LiteralPath (Join-Path $root "collection-$stamp-x4.json") -Raw | ConvertFrom-Json;$f=Get-Content -LiteralPath (Join-Path $root "collection-$stamp-frequency.json") -Raw | ConvertFrom-Json
 $receipt.collection=$stamp;$receipt.last_x4=$x4.frames[-1];$receipt.last_frequency=$f.frames[-1];$receipt.pass=$true;Save-Receipt
 Write-Output 'V15_LOADED_AND_FOUR_CHANNELS_VALIDATED'
 Write-Output ('LINK_UP='+$f.frames[-1].flags.link_up)
}catch{
 $receipt.error=$_.Exception.Message
 if($receipt.running_image -eq 'v15'){
  & $vivado -mode batch -nojournal -nolog -notrace -source (Join-Path $root 'restore-v14.tcl') *> (Join-Path $root 'restore-v14-after-failure.log')
  $receipt.running_image=if($LASTEXITCODE -eq 0){'v14-restored'}else{'Restoration requires inspection'}
 }elseif(Test-Path -LiteralPath $log){
  if(Select-String -LiteralPath $log -SimpleMatch -Pattern 'DEPLOYED_VOLATILE_ROLLBACK_PASS' -Quiet){$receipt.running_image='v14-restored'}
 }
 Save-Receipt;throw $receipt.error
}finally{$receipt.finished_utc=[DateTime]::UtcNow.ToString('o');Save-Receipt}
