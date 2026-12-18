# Read-only enumeration; does not install a driver or access BAR memory.
[CmdletBinding()]
param([string]$OutputPath)
$ErrorActionPreference = 'Stop'
$devices = @(Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'PCI\*' } | ForEach-Object {
    [ordered]@{ InstanceId = $_.InstanceId; Name = $_.FriendlyName; Status = [string]$_.Status; Class = $_.Class }
})
$result = [ordered]@{
    TimestampUtc = [DateTime]::UtcNow.ToString('o')
    Scope = 'Windows PCI enumeration only; no BAR, link-speed, DMA, or MCPU validation'
    Devices = $devices
}
$json = $result | ConvertTo-Json -Depth 5
if ($OutputPath) { $json | Set-Content -LiteralPath $OutputPath -Encoding UTF8 }
$json
