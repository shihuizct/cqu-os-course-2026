#!/usr/bin/env bash
# 将组号占位从 OS-G01 改为实际组号 12（OS-G12），只改独立副本，不动 03 主源码
set -e
EXT="$HOME/os-course/03-qemu-labs-ext"
REC="/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/阶段1-启动与输出"
cd "$EXT/lab1-group"
sed -i 's/OS-G01/OS-G12/' src/main.c
grep -n "OS-G12" src/main.c
rm -rf "$EXT/build1"
cmake -S src -B "$EXT/build1" >/dev/null
cmake --build "$EXT/build1" --parallel 4 >/dev/null
cd "$HOME/os-course/03-qemu-labs"
timeout 3 bash tools/qemu.sh "$EXT/build1/miniEuler.elf" > "$REC/group_banner_serial.uart" 2>/dev/null || true
aarch64-linux-gnu-strings "$EXT/build1/miniEuler.elf" | grep Metal > "$REC/group_banner_strings.txt"
sha256sum "$EXT/build1/miniEuler.elf" "$EXT/build1/miniEuler.bin" > "$REC/group_banner_SHA256SUMS.txt"
echo "=== serial ==="; od -An -tx1 "$REC/group_banner_serial.uart"
echo "=== strings ==="; cat "$REC/group_banner_strings.txt"
echo "=== sums ==="; cat "$REC/group_banner_SHA256SUMS.txt"
