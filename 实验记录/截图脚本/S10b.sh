#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "shortuart out/lab10/serial.uart | sed -n '27,40p'"
run "uart out/lab10/serial.uart | grep -c 'miniEuler # '"
shot_done S10b
