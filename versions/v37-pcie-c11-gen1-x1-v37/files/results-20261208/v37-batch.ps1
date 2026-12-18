# v37 post-restart test window. Run elevated. Safe MMIO tests first, DMA last (a DMA hang wedges the card).
$ErrorActionPreference = 'Continue'
$res  = 'C:\Users\<user>\MCPU-bench\results\v37'
$scan = 'C:\Users\<user>\MCPU-bench\mcpu-scan-v36.exe'
$pci  = 'C:\Users\<user>\MCPU-driver\mcpupcie.exe'
$camp = 'C:\Users\<user>\MCPU-driver\campaigns'
$log  = "$res\v37-batch.txt"
function Step($name, [scriptblock]$b) {
  "=== $name  $(Get-Date -Format o)" | Out-File $log -Append -Encoding utf8
  & $b 2>&1 | ForEach-Object { "$_" } | Out-File $log -Append -Encoding utf8
  "=== exit $LASTEXITCODE" | Out-File $log -Append -Encoding utf8
}
Set-Location $res
"v37 batch start $(Get-Date -Format o)" | Out-File $log -Encoding utf8
Step 'device'   { Get-PnpDevice -PresentOnly | ? InstanceId -like '*VEN_10EE*' | fl FriendlyName,Status,Problem | Out-String }
Step 'info'     { & $pci info }
foreach ($c in 'counter','primary','context') { Step "replay $c" { & $pci replay "$camp\restored-c11-$c-raw.jsonl" "$res\v37-$c-replies.jsonl" } }
Step 'test'     { & $scan test }
Step 'widetest' { & $scan --width 32 widetest }
Step 'bench mmio w32' { & $scan --width 32 bench "$res\v37-bench-mmio-w32.jsonl" 5 }
Step 'dma dmaprobe' { & $scan --dma dmaprobe }
Step 'dma test'     { & $scan --dma test }
Step 'dma bench'    { & $scan --dma bench "$res\v37-bench-dma.jsonl" 5 }
"v37 batch done $(Get-Date -Format o)" | Out-File $log -Append -Encoding utf8
