# 方案 A：基于 `CNTP_CVAL_EL0` 的绝对比较累进重装（消除 `lab5` Tick 漂移）

本目录在**不修改 `03-qemu-labs/` 默认基线**的前提下，以 `03-qemu-labs/lab5/src` 为完全相同的源码基底，增加默认关闭的 CMake 选项 `-DUSE_CVAL=ON/OFF`，用于在相同编译选项、链接脚本、采样逻辑与 QEMU 参数下对照验证相对定时重装（`CNTP_TVAL_EL0`）与绝对比较累进重装（`CNTP_CVAL_EL0`）的定时精度差异。

## 目录内容

- `src/`：与 `03-qemu-labs/lab5/src/` 对比仅改动 3 个文件（`CMakeLists.txt`、`bsp/timer.c`、`kernel/tick/prt_tick.c`），`main.c` 采样与打印逻辑完全未改。
- `cval.patch`：相对 `03-qemu-labs/lab5/src/` 的完整 `diff -ruN` 补丁。
- `run_experiment.py`：一键构建 4 套镜像（`TVAL/CVAL × 1000/500 Hz`）、校验 `USE_CVAL=OFF` 与基线 `.bin` SHA-256 逐字节一致、执行 `N=10` 轮 ABAB 交替实验并输出统计汇总。
- `plot_s11.py`：根据 `results/summary.json` 生成 `Overleaf报告模板/images/S11.png`。
- `results/`：已归档的 `N=10` 轮实测数据（`summary.json`、`rounds.csv`、`raw/` 40 份原始 `.uart` 串口日志、GDB 追赶保护验证日志 `catchup_gdb.txt` / `catchup_gdb.uart`）。

## 复现命令

```bash
# 1. 重跑 N=10 轮交替对照实验（约 25 秒）
python3 05-improvements/lab5-cval/run_experiment.py 10

# 2. 重新生成 S11.png（需已安装 python3-matplotlib 与 fonts-wqy-zenhei）
python3 05-improvements/lab5-cval/plot_s11.py

# 3. 确认 03-qemu-labs 默认基线未受影响（12 行 PASS）
cd 03-qemu-labs && python3 tools/check.py && cat out/results.txt
```
