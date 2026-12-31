#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "cat out/lab1/serial.uart"
run "astrings ../03*/build1/miniEuler.elf | grep Metal"
run "cd \$REC/阶段1-启动与输出"
run "cat group_banner_serial.uart"
run "od -An -tx1 group_banner_serial.uart"
shot_done S01b
