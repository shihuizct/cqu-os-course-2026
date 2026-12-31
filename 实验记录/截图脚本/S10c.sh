#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "shortuart out/lab10c/serial.uart | sed -n '8,15p'"
run "cd \$REC/阶段7-中断Shell"
run "shortuart 02_topxxx_serial.uart | sed -n '9,13p'"
shot_done S10c
