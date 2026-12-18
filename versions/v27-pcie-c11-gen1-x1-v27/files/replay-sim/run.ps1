param([string]$name)
$ErrorActionPreference='Stop'
$S=Split-Path -Parent $MyInvocation.MyCommand.Path; $B='C:\AMDDesignTools\2025.2\Vivado\bin'
$M='<NAS>\MCPU_Project\pcie-mcpu-gen1-x1-v1\rtl'
$W="$S\$name"; New-Item -ItemType Directory -Force $W | Out-Null; Set-Location $W
Copy-Item "$M\fabric_engine.v","$M\mcpu_axil_mailbox.v" $W
Copy-Item "$S\vec-$name.hex" "$W\vectors.hex"
$n=(Get-Content "$W\vectors.hex" | Measure-Object -Line).Lines; Set-Content -Encoding ascii "$W\count.hex" ("{0:x}" -f $n)
& "$B\xvlog.bat" --sv fabric_engine.v mcpu_axil_mailbox.v "$S\tb_mailbox_replay.sv" *> c-xvlog.out; if($LASTEXITCODE){throw "xvlog"}
& "$B\xelab.bat" --timescale 1ns/1ps tb_mailbox_replay -s replay *> c-xelab.out; if($LASTEXITCODE){throw "xelab"}
& "$B\xsim.bat" replay -runall *> c-xsim.out
Select-String -Path c-xsim.out -Pattern 'ALL_MAILBOX|MAILBOX_REPLAY_FAIL|MISMATCH|Fatal|ERROR' | Select-Object -First 25 | ForEach-Object { $_.Line }

