#!/bin/bash
set -e
D=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad/v36/drv
B=/opt/mcpu-windrv-v36; mkdir -p $B; cp $D/mcpubar.c $B/; cd $B
x86_64-w64-mingw32-gcc -O2 -Wall -Wextra -Werror -std=gnu11 \
  -I/usr/share/mingw-w64/include/ddk -D_AMD64_ -DNTDDI_VERSION=0x0A000000 \
  -fno-stack-protector -fno-builtin -mno-stack-arg-probe -fno-asynchronous-unwind-tables \
  -nostdlib -shared -Wl,--subsystem,native -Wl,--entry,DriverEntry \
  -Wl,--image-base,0x140000000 -Wl,--dynamicbase -Wl,--nxcompat -Wl,--high-entropy-va \
  -Wl,--file-alignment,0x1000 -Wl,--section-alignment,0x1000 \
  -o mcpubar.sys mcpubar.c -lntoskrnl -lhal
x86_64-w64-mingw32-objdump -h mcpubar.sys | grep -E '^\s+[0-9]+ ' -A1 | paste - - | awk '{print $2, $NF, $(NF-1), $(NF-2)}'
x86_64-w64-mingw32-objdump -p mcpubar.sys | grep -E 'DllCharacteristics|Subsystem|DLL Name'
mkdir -p $D/out; cp mcpubar.sys $D/out/; sha256sum mcpubar.sys
x86_64-w64-mingw32-objdump -p mcpubar.sys | grep -E "KeSave|KeRestore|RtlGetEnabled"
