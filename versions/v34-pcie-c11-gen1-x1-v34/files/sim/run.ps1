param([string]$what)
# what = scan | counter | primary | context
$ErrorActionPreference='Stop'
$S=Split-Path -Parent $MyInvocation.MyCommand.Path; $B='C:\AMDDesignTools\2025.2\Vivado\bin'
$M='<NAS>\MCPU_Project\pcie-mcpu-gen1-x1-v1\rtl'
$MB="$S\..\mbsim"
$W="$S\sim-$what"; New-Item -ItemType Directory -Force $W | Out-Null; Set-Location $W
Copy-Item "$M\fabric_engine.v" $W; Copy-Item "$S\mcpu_axil_mailbox.v","$S\mcpu_scan.v" $W
if ($what -eq 'scan') { $tb="$S\tb_scan.sv"; $top='tb_scan' } else {
  $tb="$MB\tb_mailbox_replay.sv"; $top='tb_mailbox_replay'
  Copy-Item "$MB\vec-$what.hex" "$W\vectors.hex"
  $n=(Get-Content "$W\vectors.hex" | Measure-Object -Line).Lines; Set-Content -Encoding ascii "$W\count.hex" ("{0:x}" -f $n) }
& "$B\xvlog.bat" --sv fabric_engine.v mcpu_axil_mailbox.v mcpu_scan.v $tb *> c-xvlog.out; if($LASTEXITCODE){Get-Content c-xvlog.out | Select-String 'ERROR|WARNING'; throw "xvlog"}
& "$B\xelab.bat" --timescale 1ns/1ps $top -s sim *> c-xelab.out; if($LASTEXITCODE){Get-Content c-xelab.out | Select-String 'ERROR'; throw "xelab"}
& "$B\xsim.bat" sim -runall *> c-xsim.out
Select-String -Path c-xsim.out -Pattern 'ALL_|FAIL|MISMATCH|Fatal|ERROR| OK' | Select-Object -First 30 | ForEach-Object { $_.Line }
