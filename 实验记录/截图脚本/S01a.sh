#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "python3 tools/check.py 1 2"
run "cat out/lab1/serial.uart"
run "od -An -tx1 out/lab1/serial.uart"
run "sym out/lab1/miniEuler.elf '__text_start|__os_sys_sp_end|out_str'"
run "gdbp 'Breakpoint 1, main' out/lab1/gdb.txt"
shot_done S01a
