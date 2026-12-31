#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "uname -srmo"
run "lsb_release -ds 2>/dev/null"
run "cmake --version | head -1"
run "aarch64-linux-gnu-gcc --version | head -1"
run "qemu-system-aarch64 --version | head -1"
run "gdb-multiarch --version | head -1"
run "dtc --version"
run "cmake -S lab1/src -B out/manual1 2>&1 | tail -1"
run "cmake --build out/manual1 --parallel 4 2>&1 | tail -1"
run "ls -lh out/manual1/miniEuler.{elf,bin,map}"
shot_done S00a
