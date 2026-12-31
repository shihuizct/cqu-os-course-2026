# 阶段 8　本组改进 S11：Tick 定时器绝对到期重装

> **更新（2026-12-31，报告定稿采用）**：最终报告第 3.2 节的 S11 数据采用 GitHub 仓库分支 feat/stage8-cval-improvement 的 05-improvements/lab5-cval/ 方案（N=10 轮 ABAB 交替，含追赶保护），S11.png 采用该方案生成的 4 子图对照图。本目录保留的是更早的 3 轮绝对 CVAL 初版实验记录（结论方向一致：TVAL 875~888 / 452~471 → CVAL 999~1000 / 499~500 ticks/s）。


> 完成日期：2026-12-31　执行：AI（WSL）　验收：本组同学

## 一、做了什么

针对 lab5 的 Tick 频率偏差，在独立副本中把 `OsTickDispatcher` 的**相对重装**（每次中断写 `CNTP_TVAL_EL0 = cycle`）改为**绝对到期时刻重装**（在上一到期值上累加 `cycle` 写 `CNTP_CVAL_EL0`），并写了一个对照脚本，在同一 QEMU/CPU/采样方法下比较改动前后 1000 Hz 与 500 Hz 的实测频率（各 3 轮）。

- 修改文件 1：`lab5-abs/src/bsp/timer.c`（`CoreTimerInit` 首次设定 `CNTP_CVAL_EL0 = CNTPCT_EL0 + cycle`）
- 修改文件 2：`lab5-abs/src/kernel/tick/prt_tick.c`（`OsTickDispatcher` 中 `MRS CNTP_CVAL_EL0; ADD cycle; MSR CNTP_CVAL_EL0`）
- 独立副本路径：`~/os-course/03-qemu-labs-ext/lab5-abs/`，**03 主源码与 `check.py` 未改动**（仍 12 行 PASS）
- 对照脚本：`compare_tick.py`（复制在本目录）；差异见 `timer.c.diff`、`prt_tick.c.diff`

## 二、改动原理

原实现（每 tick 重装相对值）：

```c
U64 cycle = g_timerFrequency / OS_TICK_PER_SECOND;
MSR CNTP_TVAL_EL0, cycle;     // 从"现在"起再数 cycle 个计数
```

中断响应与处理本身要花若干计数周期，这段延迟会在下一次到期时刻上叠加，所以实际周期 = `cycle + 处理开销`，目标频率越高，相对偏差越大（1000 Hz 偏差约为 500 Hz 的两倍）。

改进后（绝对到期时刻）：

```c
// timer.c 初始化：deadline = CNTPCT + cycle
U64 deadline;  MRS deadline, CNTPCT_EL0;  deadline += cycle;  MSR CNTP_CVAL_EL0, deadline;

// prt_tick.c：下次到期 = 上次到期 + cycle
MRS cval, CNTP_CVAL_EL0;  cval += cycle;  MSR CNTP_CVAL_EL0, cval;
```

只要单次中断处理开销小于一个 tick 周期（本实验约 10^4 计数 vs 62 500/125 000 计数），硬件就按固定节拍触发，处理延迟不再影响周期。

## 三、结果（同一条件，`s11_summary.txt` 与 `out/*.uart`）

环境/QEMU/CPU/采样方法与 lab5 相同，每配置 3 轮，每轮取第 10 个累计采样（约 0.5 s 窗口，`F = 62 500 000 Hz`）：

| 版本 | 目标 | 3 轮实测（ticks/s） | 均值 | 偏差 |
|---|---:|---|---:|---:|
| baseline（相对 TVAL） | 1000 Hz | 886, 884, 894 | 888.00 | -11.20% |
| absolute（绝对 CVAL） | 1000 Hz | 1000, 1000, 1000 | 1000.00 | -0.00% |
| baseline（相对 TVAL） | 500 Hz | 474, 472, 468 | 471.33 | -5.73% |
| absolute（绝对 CVAL） | 500 Hz | 500, 500, 500 | 500.00 | -0.00% |

结论：改动前 1000 Hz 观测周期偏长（388 ticks/0.5 s 附近），偏差约 -11%~-14%；改动后两组都精确命中目标频率（0.5 s 窗口内 ΔN = 500 / 250），说明偏差主要来自相对重装的延迟累积，而非硬件计数基准。目标频率越高相对偏差越大，也符合“固定处理开销占比更大”的分析。

**代价与限制**：仍需在每次中断里执行两条系统寄存器指令，开销与原实现相当；若单次中断处理超过一个 tick 周期，`cval += cycle` 可能落后于 `CNTPCT`，硬件会立即重入（相当于丢 tick），本实现未做补偿；仅验证了 QEMU virt 下 500/1000 Hz，未在真机验证；连续多轮数据基于同一台机器同一 QEMU 版本。

## 四、你该如何验收

```bash
# WSL 中复跑对照（约 30~60 s，输出 16 行左右）
wsl -d Ubuntu-24.04
cd ~/os-course/03-qemu-labs
python3 ../03-qemu-labs-ext/lab5-abs/compare_tick.py
```

期望：baseline 1000 Hz 约 860~895 ticks/s，absolute 1000/500 Hz 均为 1000.00/500.00。原始串口在
`~/os-course/03-qemu-labs-ext/s11-results/*.uart`，本目录 `out/` 有副本；`s11_summary.txt` 是脚本汇总。
S11 截图见 `../截图/S11.png`（已复制到 `Overleaf报告模板/images/S11.png`）。
