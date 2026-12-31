#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "python3 tools/check.py 6 6c"
run "uart out/lab6/serial.uart | grep -E 'task|exit|IDLE' | uniq -c"
run "uart out/lab6c/serial.uart | grep -E 'task|exit|IDLE' | uniq -c"
shot_done S06
