#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "python3 tools/check.py 10 10c"
run "shortuart out/lab10/serial.uart | sed -n '8,22p'"
shot_done S10a
