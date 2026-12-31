#!/usr/bin/env bash
. "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/common.sh"
run "cd out/manual1"
run "rdf -h miniEuler.elf | grep -E 'Class|Type|Machine|Entry'"
run "rdf -lW miniEuler.elf | grep LOAD"
run "rdf -lW miniEuler.elf | grep -c INTERP"
run "sha256sum miniEuler.{elf,bin} | cut -c1-16,65-"
shot_done S00b
