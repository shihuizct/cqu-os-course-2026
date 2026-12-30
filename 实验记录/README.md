# 操作系统大作业 · 实验记录总览（阶段 0 ~ 7）

> 完成日期：2026-12-30　执行：AI（WSL Ubuntu-24.04）　验收：本组同学
> 范围：按课程要求完成 8 个主实验 + 4 个对照（共 12 个用例），每个阶段一份 `README.md` 说明“做了什么 / 步骤 / 结果 / 你怎么验收”，并保留本组原始证据。

## 一、阶段索引

| 阶段 | 覆盖用例 | 结论（本机实测） | 说明文件 |
|---|---|---|---|
| 0 环境与基线 | 全部 12 例 + 4 个断点 | 12 行 PASS；4 个断点现场与指导书一致 | [阶段0-环境与基线/README.md](阶段0-环境与基线/README.md) |
| 1 启动与输出 | lab1、lab2 | PASS；lab1 输出 28 字节 `AArch64 Bare Metal [OS-L1]\r\n`（`out_str` 数组 29 字节，含结尾 NUL）；lab2 截断 511 + `rc=0`；附加：组号标记、长度边界 0~513 | [阶段1-启动与输出/README.md](阶段1-启动与输出/README.md) |
| 2 异常与系统调用 | lab4 | PASS；ESR=`0x56000000` EC=15，ELR `0x40200174/0x4020017c`，x8=1/99 | [阶段2-异常与系统调用/README.md](阶段2-异常与系统调用/README.md) |
| 3 Tick 计时 | lab5、lab5c | PASS；1000 Hz 实测 853.74 ticks/s，500 Hz 实测 448.00 ticks/s | [阶段3-Tick计时/README.md](阶段3-Tick计时/README.md) |
| 4 任务与调度 | lab6、lab6c | PASS；`1×10→2×10` ↔ `2×10→1×10`，2 次 exit + IDLE | [阶段4-任务与调度/README.md](阶段4-任务与调度/README.md) |
| 5 信号量 | lab7、lab7c | PASS；P/V 顺序随初值 0/1 变化；错误码 `2000705/2000712/2000702`，`probe reuse OK` | [阶段5-信号量/README.md](阶段5-信号量/README.md) |
| 6 分页 | lab8 | PASS；SCTLR=`0xc5183d`，TTBR0=`0x40a00000`，3 个 VA=PA，`0x9001000` fault | [阶段6-分页/README.md](阶段6-分页/README.md) |
| 7 中断 Shell | lab10、lab10c + 02 对照 | PASS；13 提示符；271 入队/29 丢弃并恢复；02 `topxxx` 误匹配已复现 | [阶段7-中断Shell/README.md](阶段7-中断Shell/README.md) |

## 二、运行环境

- 工作目录（WSL 内）：`~/os-course/03-qemu-labs`（主），`~/os-course/01-kp-source`、`~/os-course/02-qemu-port`（对照）；`03-qemu-labs-ext` 为附加实验副本。
- 工具版本与 ZIP 校验值：见 [阶段0-环境与基线/environment_actual.txt](阶段0-环境与基线/environment_actual.txt)。
- Windows 侧原始资料未改动；`实验记录/` 是本次新增目录。

## 三、总验收：建议按这个顺序看

1. **一键复跑全部用例**（约 1~2 分钟，重写 `~/os-course/03-qemu-labs/out/`）：

   ```bash
   # PowerShell 进入 WSL
   wsl -d Ubuntu-24.04
   cd ~/os-course/03-qemu-labs
   python3 tools/check.py && cat out/results.txt
   ```

   期望 12 行 `PASS`（lab1、lab2、lab4、lab5、lab5c、lab6、lab6c、lab7、lab7c、lab8、lab10、lab10c）。lab5 的观测频率会随后台负载波动，只要 PASS 即可；报告里引用某一次完整运行的数据（`results.txt` 与对应 `out/lab*/serial.uart` 同时留存）。

2. **断点复跑**：

   ```bash
   bash tools/debug.sh
   grep -n "Breakpoint 1," out/lab1/gdb.txt out/lab4/gdb.txt out/lab8/gdb.txt out/lab10/gdb.txt
   ```

3. **逐个阶段验收**：每个阶段 `README.md` 的“四、你该如何验收”给出了 2~5 条可直接复制的命令、期望输出和对应证据文件。
4. **看证据文件**：`阶段N-*/out/lab*/` 下有 `serial.uart`（原始串口字节）、`input.txt`（自动测试发送的字节）、`elf.txt`/`asm.txt`（ELF 头部与反汇编）、`gdb.txt`（断点现场，仅 lab1/4/8/10）、`miniEuler.map`、`SHA256SUMS`。

## 四、每个阶段 README 的统一结构

- **一、做了什么**：本阶段范围与涉及的关键源码/功能。
- **二、执行步骤**：实际敲过的命令（可在 WSL 中原样重放）。
- **三、结果**：串口关键行、寄存器/数值、代码路径与结论（可直接用于报告正文）。
- **四、你该如何验收**：你亲自复核的命令 + 预期结果 + 本目录证据清单。

## 五、需要你们确认/后续处理的事项

1. **组号占位**：阶段 1 的组号实验用了示例标记 `OS-G01`（`lab1-group` 副本）。请把实际组号告诉我（或自行把 `lab1/src/main.c` 中 `OS-L1` 改成组号并同步 `tools/check.py` 期望），S01 截图需使用实际组号。
2. **报告截图（S00–S10 PNG）**：按约定这一轮先以文本证据为主，尚未生成 PNG；阶段 7 之后可基于这些串口/反汇编/GDB 记录整理。
3. **数据一致性**：阶段 0 全量运行的 lab5 观测值为 820.00/452.00，阶段 3 重跑为 853.74/448.00；报告请统一引用其中一次完整运行的三元组（`results.txt` + 对应 `serial.uart`）。
4. **未做**：报告正文、S11 自选改进对照、5 分钟视频、打包提交（原计划不在本次阶段 1~7 内）。
