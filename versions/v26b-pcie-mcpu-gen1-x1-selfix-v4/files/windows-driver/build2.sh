#!/bin/bash
set -e
D=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad/mcpudrv
B=/opt/mcpu-windrv; cd $B; cp $D/mcpupcie.c .
x86_64-w64-mingw32-gcc -O2 -Wall -Wextra -Werror -o mcpupcie.exe mcpupcie.c -static
ls -la mcpupcie.exe mcpubar.sys
mkdir -p $D/out; cp mcpubar.sys mcpupcie.exe $D/out/