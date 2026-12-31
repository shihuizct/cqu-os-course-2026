#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "python3 tools/check.py 8"
run "uart out/lab8/serial.uart | grep -E 'SCTLR|VA='"
run "gdbp 'Breakpoint 1, main' out/lab8/gdb.txt | grep -v asm"
shot_done S08
