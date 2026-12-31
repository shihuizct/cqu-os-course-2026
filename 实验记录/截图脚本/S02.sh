#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "python3 tools/check.py 2"
run "uart out/lab2/serial.uart | grep -E 'int format|formats:'"
run "grep -ao 'A\{100,\}' out/lab2/serial.uart | tr -d '\n' | wc -c"
run "cat \$REC/阶段1-启动与输出/lab2_boundary_summary.txt"
shot_done S02
