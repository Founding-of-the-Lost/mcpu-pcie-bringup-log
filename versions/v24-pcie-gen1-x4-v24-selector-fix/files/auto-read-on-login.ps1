$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
$receipt=@{action='One-time read-only FPGA startup collection'; pass_scope='Successful collection and packet identity validation only; not PCIe link success'; started_utc=(Get-Date).ToUniversalTime().ToString('o'); pass=$false; attempts=0}
for($attempt=1;$attempt -le 3;$attempt++){
 $receipt.attempts=$attempt
 try{
  & (Join-Path $root 'check-after-restart-readonly.ps1') *> (Join-Path $root "automatic-read-$stamp-attempt$attempt.log")
  $receipt.pass=$true
  break
 }catch{
  $receipt.last_error=$_.Exception.Message
  if($attempt -lt 3){Start-Sleep -Seconds 5}
 }
}
$receipt.finished_utc=(Get-Date).ToUniversalTime().ToString('o')
$receipt | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "automatic-read-$stamp-receipt.json")
if(-not $receipt.pass){throw 'Automatic read failed; no programming or reset attempted'}

