$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
try {
 & "$env:WINDIR\System32\pnputil.exe" /scan-devices *> (Join-Path $root 'admin-pnp-scan.log')
 $code=$LASTEXITCODE
 [IO.File]::WriteAllText((Join-Path $root 'admin-pnp-scan-result.json'),(@{scope='User-visible UAC elevation for standard hardware rescan only';exit_code=$code;observed_utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json))
 exit $code
} catch {
 [IO.File]::WriteAllText((Join-Path $root 'admin-pnp-scan-result.json'),(@{error=$_.Exception.Message;observed_utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json))
 exit 1
}
