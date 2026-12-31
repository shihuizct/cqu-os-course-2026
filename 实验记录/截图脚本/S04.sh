#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "python3 tools/check.py 4"
run "uart out/lab4/serial.uart | grep -E 'SVC|num|Hello|Unimpl'"
run "gdbp 'Breakpoint 1, OsExc' out/lab4/gdb.txt"
shot_done S04
