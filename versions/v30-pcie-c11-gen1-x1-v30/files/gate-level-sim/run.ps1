param([string]$name)
$ErrorActionPreference='Stop'
$S=Split-Path -Parent $MyInvocation.MyCommand.Path; $B='C:\AMDDesignTools\2025.2\Vivado\bin'
$M='<NAS>\MCPU_Project\pcie-mcpu-gen1-x1-v1\rtl'
$W="$S\$name"; New-Item -ItemType Directory -Force $W | Out-Null; Set-Location $W
Copy-Item "$M\mcpu_axil_mailbox.v" $W
Copy-Item "$S\..\mbsim\vec-$name.hex" "$W\vectors.hex"
$n=(Get-Content "$W\vectors.hex" | Measure-Object -Line).Lines; Set-Content -Encoding ascii "$W\count.hex" ("{0:x}" -f $n)
& "$B\xvlog.bat" "$S\fe_gate.v" mcpu_axil_mailbox.v 'C:\AMDDesignTools\2025.2\Vivado\data\verilog\src\glbl.v' *> c-xvlog1.out; if($LASTEXITCODE){throw "xvlog gate"}
& "$B\xvlog.bat" --sv "$S\..\mbsim\tb_mailbox_replay.sv" *> c-xvlog2.out; if($LASTEXITCODE){throw "xvlog tb"}
& "$B\xelab.bat" --timescale 1ns/1ps -L unisims_ver tb_mailbox_replay glbl -s gate *> c-xelab.out; if($LASTEXITCODE){throw "xelab"}
& "$B\xsim.bat" gate -runall *> c-xsim.out
Select-String -Path c-xsim.out -Pattern 'ALL_MAILBOX|MAILBOX_REPLAY_FAIL|MISMATCH|Fatal|ERROR|progress' | Select-Object -Last 30 | ForEach-Object { $_.Line }

