# 阶段 8　独立交叉复核、本组自选改进（方案 A）与报告交付素材

> 完成日期：2026-12-30  
> 复核与研发署名：**`4931`**（**占位符，提交前请按根目录 `TODO_提交前必改清单.md` 替换为真实姓名与学号**）  
> `lab1` 自定义标记：暂沿用 **`OS-G01`**（**占位符，待小组定稿后同步替换**）  
> 协作分工说明：本文档为向负责 LaTeX 排版组员交付的一手结构化素材，**未修改 `Overleaf报告模板/` 下任何 `.tex` 文件**，仅产出并校验了 `Overleaf报告模板/images/S11.png`。

---

## 一、独立交叉复核记录（供报告第 4.3 节《小组分工与复核》）

### 1.1 复核环境与队友环境对照

复核人 `4931` 在另一台独立 WSL2（Ubuntu 24.04.4 LTS）环境中全新安装交叉工具链与仿真调试工具后，对 `03-qemu-labs/` 基线（commit `0ebc50b`）独立执行了全量自动验收与 GDB 断点验证。详细版本记录见 `cross_verify/environment_4931.txt`。

| 工具 / 环境项 | 指导书参考环境 | 队友基线（阶段 0） | 复核人 `4931` 独立环境（阶段 8） |
| --- | --- | --- | --- |
| 操作系统 | Ubuntu 22.04.5 | Ubuntu 24.04.5 LTS (WSL2 6.6.114) | Ubuntu 24.04.4 LTS (WSL2 6.6.87) |
| CMake / Make | 3.22.1 / — | 3.28.3 / — | 3.28.3 / 4.3 |
| Python | 3.10.12 | 3.12.3 | 3.12.3（另含 matplotlib 3.6.3） |
| AArch64 GCC | 11.4.0 | 13.3.0 (`13.3.0-6ubuntu2~24.04.2`) | 13.3.0 (`13.3.0-6ubuntu2~24.04.2`) |
| GNU Binutils (`ld`) | 2.38 | 2.42 | 2.42 |
| QEMU (`aarch64`) | 6.2.0 | 8.2.2 (`1:8.2.2+ds-0ubuntu1.20`) | 8.2.2 (`1:8.2.2+ds-0ubuntu1.20`) |
| GDB (`multiarch`) | 12.1 | 15.1 | 15.1 |
| DTC | 1.6.1 | 1.7.0 | 1.7.0 |

### 1.2 独立复跑命令与验收结果

```bash
cd /home/siqi0/cqu-os-course-2026/03-qemu-labs
python3 tools/check.py && cat out/results.txt
bash tools/debug.sh
(cd out/lab8 && sha256sum -c SHA256SUMS)
```

1. **`check.py` 全量 12 用例全部 PASS**（归档见 `cross_verify/results.txt`）：
   ```text
   PASS lab1  serial checks
   PASS lab2  serial checks
   PASS lab4  serial checks
   PASS lab5  1000 Hz, observed 876.00 ticks/s
   PASS lab5c  500 Hz, observed 452.00 ticks/s
   PASS lab6  serial checks
   PASS lab6c  serial checks
   PASS lab7  serial checks
   PASS lab7c  serial checks
   PASS lab8  serial checks
   PASS lab10  13 prompts; CR/LF/CRLF, editing, 0/1/271/272, burst
   PASS lab10c  300 bytes: 271 queued, 29 dropped; top recovered
   ```
2. **`debug.sh` 全部 4 处 GDB 断点准确命中**（归档见 `cross_verify/lab{1,4,8,10}_gdb.txt`），寄存器与内存读数与队友阶段 0 记录及指导书完全一致：

| 实验 | 断点位置 | 独立复核读数（复核人 `4931`） | 核对结论 |
| --- | --- | --- | --- |
| `lab1` | `main` (`0x402000d8`) | `sp=0x40220140`（`== &__os_sys_sp_end`，16 字节对齐），`out_str="AArch64 Bare Metal [OS-L1]\r\n"` | 与阶段 0 一致 |
| `lab4` | `OsExcHandleFromLowElEntry` (`0x40202a84`) | `excRegs->esr=0x56000000`（`EC=0x15`），`xregs[22](x8)=0x1`，`xregs[30](x0)="Hello, my first system call!"` | 与阶段 0 一致 |
| `lab8` | `main` (`0x40200110`) | `SCTLR=0xc5183d`（M/C/I 均置位），`TTBR0_EL1=0x40a00000`，L0 表前两项 `0x40a02003 / 0x40a01003` | 与阶段 0 一致 |
| `lab10` | `ShellTask` (`0x402036cc`) | `SCTLR=0xc50838`（M=0，未启用 MMU），PL011 `IMSC(0x09000038)=0x50`（RXIM+RTIM） | 与阶段 0 一致 |

3. **`lab8` 产物校验**：`sha256sum -c SHA256SUMS` 返回 `miniEuler.elf: OK`、`miniEuler.bin: OK`。

### 1.3 给写报告组员的关键口径提醒

> **重要提醒 1（`lab5/5c` 数据三元组锁定）**：由于相对定时重装受 WSL2/QEMU 瞬时调度抖动影响，仓库内存在三组不同轮次的 `lab5 / lab5c` 观测频率——阶段 0（`820.00 / 452.00`）、阶段 3（`853.74 / 448.00`）、阶段 8 复核（`876.00 / 452.00`）。**报告第 2 章正文表格与 `S05.png` 必须锁定同一次完整运行的三元组**（`results.txt` + `out/lab5/serial.uart` + `out/lab5c/serial.uart`），切勿跨轮次混用，也勿直接照抄指导书参考值 `915.92 / 474.00`。
>
> **重要提醒 2（待替换占位符）**：`lab1` 标记当前暂用 `OS-G01`，本阶段署名暂用 `4931`，提交前请按根目录 `TODO_提交前必改清单.md` 与全组同步定稿并替换。

---

## 二、本组优化与创新素材包（供报告第 3.2 节 + `S11.png`）

### 2.1 问题动机与痛点（结合前期实测证据）

在阶段 3 与阶段 8 的 `lab5`（1000 Hz）/ `lab5c`（500 Hz）基线实测中，在 `CNTFRQ_EL0 = 62,500,000 Hz` 下，实测 Tick 观测频率稳定显著低于配置目标（1000 Hz 仅约 820–886 ticks/s，偏差约 `-11% ~ -18%`；500 Hz 仅约 440–458 ticks/s，偏差约 `-8% ~ -12%`）。

追踪 `03-qemu-labs/lab5/src/bsp/timer.c` 与 `kernel/tick/prt_tick.c` 定位到根因：
1. **相对定时器重装导致延迟逐次线性累积**：`OsTickDispatcher()` 每次进入中断后通过 `MSR CNTP_TVAL_EL0, cycle` 写入相对倒计数值（62,500 或 125,000 计数）。依据 ARMv8-A Generic Timer 架构语义，写 `CNTP_TVAL_EL0` 会将比较值设为 `CNTP_CVAL_EL0 = CNTPCT_EL0_now + cycle`。从上一次定时到期到执行 `MSR` 之间经历的中断识别、QEMU TCG 翻译块退出、异常现场保存（`prt_vector.S` 压栈全部通用寄存器）、GIC 确认（`OsHwiNumGet`）以及中断分发耗时 $\delta_k > 0$ 会直接叠加到下一次周期上，使 $N$ 个周期后的总耗时变为 $N\Delta + \sum_{k=1}^N \delta_k$，漂移随时间单调线性放大。
2. **不必要的控制寄存器关开与重复除法**：原 `OsTickDispatcher()` 每次中断都重复执行 `g_timerFrequency / OS_TICK_PER_SECOND` 64 位除法，并执行 `CNTP_CTL_EL0=0 -> ISB -> TVAL -> CNTP_CTL_EL0=1 -> ISB` 两次控制寄存器翻转，进一步放大 QEMU 陷入开销。

### 2.2 改进方案设计（方案 A：绝对比较寄存器 `CNTP_CVAL_EL0` 累进重装 + 追赶保护）

为确保**不破坏 `03-qemu-labs/` 默认基线**且支持严格同条件对照，在独立目录 `05-improvements/lab5-cval/` 中基于 `03-qemu-labs/lab5/src` 引入默认关闭的 CMake 宏开关 `-DUSE_CVAL=ON/OFF`（`OS_TIMER_USE_CVAL`），核心改动仅涉及 3 个文件（完整补丁见 `05-improvements/lab5-cval/cval.patch`，`main.c` 采样与串口打印逻辑一字节未改）：

1. **`05-improvements/lab5-cval/src/CMakeLists.txt`**：复用 `03-qemu-labs/tools/virt.cmake` 统一编译与链接配置，新增：
   ```cmake
   option(USE_CVAL "Use absolute CNTP_CVAL_EL0 reload instead of relative CNTP_TVAL_EL0" OFF)
   if(USE_CVAL)
       add_compile_definitions(OS_TIMER_USE_CVAL=1)
   endif()
   ```
2. **`05-improvements/lab5-cval/src/bsp/timer.c`**：在 `CoreTimerInit()` 中一次性预计算单周期计数 `g_tickCycles = g_timerFrequency / OS_TICK_PER_SECOND`，读取当前 `CNTPCT_EL0`，写入首个绝对比较值 `g_nextTickCval = now + g_tickCycles` 至 `CNTP_CVAL_EL0`，随后使能 `CNTP_CTL_EL0 = 1` 并打开 IRQ。
3. **`05-improvements/lab5-cval/src/kernel/tick/prt_tick.c`**：在 `OsTickDispatcher()` 中改为绝对期限累进更新，并加入**防中断风暴的网格相位对齐追赶保护**（采用回绕安全的有符号差值判断 `(S64)(now - g_nextTickCval) >= 0`）：
   ```c
   intSave = OsIntLock();
   g_uniTicks++;
   #ifdef OS_TIMER_USE_CVAL
   /* 按绝对比较值累进重装，消除相对 TVAL 重装导致的中断响应/分发延迟累积 */
   g_nextTickCval += g_tickCycles;

   U64 now = 0;
   OS_EMBED_ASM("ISB\nMRS %0, CNTPCT_EL0" : "=r"(now) : : "memory");
   if ((S64)(now - g_nextTickCval) >= 0) {
       /* 仅在单次中断滞后超过整周期（如宿主机抢占或调试器暂停）时按相位网格前跳追赶，防止中断风暴 */
       U64 missed = (U64)(now - g_nextTickCval) / g_tickCycles + 1ULL;
       g_nextTickCval += missed * g_tickCycles;
       g_tickCatchupSkips += missed;
   }

   /* ENABLE=1 时直接更新 CNTP_CVAL_EL0 为未来时刻即可清除 ISTATUS 并重装，无需开关 CNTP_CTL_EL0 */
   OS_EMBED_ASM("MSR CNTP_CVAL_EL0, %0" : : "r"(g_nextTickCval) : "memory");
   PRT_ISB();
   OsIntRestore(intSave);
   #else
   /* 原 TVAL 实现保持逐行不变 */
   #endif
   ```

**关键设计亮点**：
- 当中断响应与分发延迟 $\delta_k < \Delta$ 时，下一次到期时刻仍锚定在绝对时间网格 $t_0 + (k+1)\Delta$，本次响应延迟在下一周期自动吸收，**无累积漂移**；
- 依据 ARMv8-A 规范，`ENABLE=1` 时向 `CNTP_CVAL_EL0` 写入大于 `CNTPCT_EL0` 的值会直接清除 `ISTATUS` 并撤销 PPI 30 电平请求，省去每次 ISR 中两次 `CNTP_CTL_EL0` 写操作；
- 当极端情况下发生超过整周期的宿主机抢占或 GDB 暂停时，追赶保护分支一次跳过已过期的网格点，避免连续重入触发中断风暴或死循环，同时记录跳过次数 `g_tickCatchupSkips` 供诊断。

### 2.3 固定不变的实验条件与等价性校验

- **仿真器与虚拟硬件**：`QEMU 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20)`，命令行完全沿用 `03-qemu-labs/tools/qemu.sh`：
  `qemu-system-aarch64 -machine virt,gic-version=3 -cpu cortex-a53 -smp 1 -m 256M -display none -serial stdio -monitor none -nic none`
- **宿主机与工具链**：Ubuntu 24.04.4 LTS（WSL2 `6.6.87.2-microsoft-standard-WSL2` x86_64），`aarch64-linux-gnu-gcc 13.3.0`，统一 `-Os -g -ffreestanding -nostdlib`。
- **采样方法与打印量**：`main.c` 完全不修改，每次运行在 `CNTFRQ = 62,500,000 Hz` 基准下每 `50 ms`（`3,125,000` 计数）采样 1 次累计 `PRT_TickGetCount()`，共 10 次累计覆盖 `0.5 s`（`31,250,000` 计数），观测频率按 `sample10.ticks × 62500000 / sample10.cycles` 计算。
- **样本量与顺序控制**：样本量 **`N = 10` 轮**，每轮按 `tval_1000 → cval_1000 → tval_500 → cval_500` **ABAB 交替执行**（共 40 次独立 QEMU 启动，脚本 `05-improvements/lab5-cval/run_experiment.py`），避免宿主机后台负载慢变偏向某一方。
- **基线逐字节等价校验**：`-DUSE_CVAL=OFF` 编译出的 `miniEuler.bin` 与 `03-qemu-labs/out/lab5{,c}/miniEuler.bin` SHA-256 完全一致：
  - 1000 Hz TVAL：`11b1024461b6fff5e805ffe6d1567dfb18b3bea9bd1a45c2f3d9b333812b4a26`（精确匹配）
  - 500 Hz TVAL：`d6babf57edcff0da6f0a7cb82d5a361b5dbfaf79f4262864dde0223aed6b2f0d`（精确匹配）

### 2.4 多轮量化对照结果（`N = 10` 轮）

原始证据路径：
- 汇总 JSON：`05-improvements/lab5-cval/results/summary.json`
- 40 次逐轮明细表：`05-improvements/lab5-cval/results/rounds.csv`
- 40 份原始串口字节流：`05-improvements/lab5-cval/results/raw/{tval_1000,cval_1000,tval_500,cval_500}/round_01..10.uart`
- 报告对比图：`Overleaf报告模板/images/S11.png`

#### 表 1：汇总量化对照表（`N = 10` 轮，单位：`ticks/s`、`%`、`µs/tick`）

| 组别 | 目标频率 (Hz) | 观测均值 (ticks/s) | 标准差 SD (ticks/s) | 范围 Min ~ Max (ticks/s) | 极差 (ticks/s) | 平均相对误差 (%) | 单 Tick 平均周期 (cycles) | 单 Tick 附加延迟 (µs/tick) |
| --- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| `TVAL` 基线 (`lab5`) | 1000 | 875.60 | 11.65 | 846.00 ~ 886.00 | 40.00 | **-12.44%** | 71,391.2 | +142.26 |
| `CVAL` 改进 (`lab5`) | 1000 | **999.39** | **1.94** | 993.86 ~ 1000.00 | **6.14** | **-0.06%** | **62,538.9** | **+0.62** |
| `TVAL` 基线 (`lab5c`) | 500 | 452.60 | 6.04 | 440.00 ~ 458.00 | 18.00 | **-9.48%** | 138,113.5 | +209.82 |
| `CVAL` 改进 (`lab5c`) | 500 | **499.40** | **1.90** | 494.00 ~ 500.00 | **6.00** | **-0.12%** | **125,152.1** | **+2.43** |

> 注：理想单 Tick 周期为 `62,500` 计数（1000 Hz，1000 µs）和 `125,000` 计数（500 Hz，2000 µs）。误差缩减幅度：1000 Hz 相对误差由 `-12.44%` 降至 `-0.06%`（**误差缩减 99.5%，SD 缩减 83.3%**）；500 Hz 相对误差由 `-9.48%` 降至 `-0.12%`（**误差缩减 98.7%，SD 缩减 68.6%**）。

#### 表 2：10 轮逐轮实测明细（单位：`ticks/s`）

| 轮次 | `tval_1000` | `cval_1000` | `tval_500` | `cval_500` | 备注 |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 885.98 | 1000.00 | 456.00 | 500.00 | CVAL 双档精确命中 |
| 2 | 882.00 | 1000.00 | 456.00 | 500.00 | CVAL 双档精确命中 |
| 3 | 878.00 | 1000.00 | 458.00 | 500.00 | CVAL 双档精确命中 |
| 4 | 886.00 | 1000.00 | 456.00 | 500.00 | CVAL 双档精确命中 |
| 5 | 876.00 | 1000.00 | 444.00 | 500.00 | CVAL 双档精确命中 |
| 6 | 846.00 | **993.86** | 450.00 | 500.00 | 宿主机瞬时抖动：`tval_1000` 同步探底，`cval_1000` 在 s3→s4 跳过 2 周期、s9→s10 跳过 1 周期 |
| 7 | 878.00 | 1000.00 | 456.00 | 500.00 | CVAL 双档精确命中 |
| 8 | 868.00 | 1000.00 | 456.00 | 500.00 | CVAL 双档精确命中 |
| 9 | 880.00 | 1000.00 | 454.00 | 500.00 | CVAL 双档精确命中 |
| 10 | 876.00 | 1000.00 | 440.00 | **494.00** | 宿主机瞬时抖动：`tval_500` 同步探底，`cval_500` 共跳过 3 周期 |

#### 窗口内漂移与异常边界分析
1. **累积漂移对比（1000 Hz，`0..500 ms`）**：在 `S11.png` 子图 (c) 中，`TVAL` 的累计 Tick 偏差 `ΔTick = 实测 - 理想` 从 50 ms 的 `-6.3 ± 1.6` 线性恶化至 500 ms 的 **`-62.2 ± 5.8` ticks**；而 `CVAL` 在全部 10 个采样点均紧贴零线（500 ms 末点仅 **`-0.3 ± 0.9` ticks**），直观验证了累积误差的彻底消除。
2. **宿主机抖动与追赶保护的真实表现**：10 轮中各有 9 轮精确达到 `1000.00 / 500.00 ticks/s`；仅在 Round 6（`cval_1000 = 993.86`）与 Round 10（`cval_500 = 494.00`）出现 3 个 Tick 缺口，且同一轮 `TVAL` 也同步跌至全场最低（`846.00 / 440.00`）。检查 Round 6 `cval_1000` 序列 `[50, 100, 150, 198, 248, 298, 348, 398, 448, 497]` 可见，s3→s4 发生一次 >2 ms 宿主机抢占被追赶保护跳过 2 周期后，s4→s9 仍以**每 50 ms 精确 +50 ticks** 稳定运行，证明相位未漂移且未引发中断风暴。
3. **GDB 注入超期滞后的确定性边界验证**（证据见 `05-improvements/lab5-cval/results/catchup_gdb.txt` 与 `catchup_gdb.uart`）：
   - 在 `OsTickDispatcher` 入口断点处人为将 `g_nextTickCval` 回拨 `10 × 62500`（触发 64 位无符号回绕至 `0xFFFFFFFFFFF8879E`）以模拟 10 个周期的严重滞后；
   - 单步执行完 `OsTickDispatcher` 后：`g_tickCatchupSkips` 由 `0` 精确增至 `10`，`g_nextTickCval` 精准恢复至网格下一格 `196522`（原 `134022 + 62500`），且 `detach` 后内核无中断风暴，顺利输出完整的 `50, 100, ..., 500` 十点样本。

### 2.5 额外开销、引入限制与未验证边界

1. **存储与代码开销（`aarch64-linux-gnu-size` 实测）**：
   - `.text`：`14,072 B` → `14,120 B`（**`+48 B`**，约 12 条 AArch64 指令）；
   - `.data`：`32 B` → `32 B`（`+0 B`）；
   - `.bss`：`131,112 B` → `131,136 B`（**`+24 B`**，3 个 `U64` 全局变量 `g_tickCycles`、`g_nextTickCval`、`g_tickCatchupSkips`）；
   - 裸镜像 `.bin`：`152,792 B` → `152,840 B`（**`+48 B` / `+0.03%`**）。
   - **运行时开销**：常规路径取消了每次 ISR 中的 64 位除法和两次 `CNTP_CTL_EL0` 翻转，仅增加 1 次 `CNTPCT_EL0` 读取与 1 次比较分支，常规路径开销整体更低。
2. **引入限制与尚未验证的边界**：
   - **超期丢 Tick 策略取舍**：为避免 GDB 暂停或长时阻塞后发生中断风暴，本实现在单次中断滞后超过 1 个周期时选择“跳过过期网格点（`g_uniTicks` 仅加 1，跳过次数计入 `g_tickCatchupSkips`）”而非补偿累加 `g_uniTicks += missed`。因此在强非实时宿主机高负载下，软件 Tick 总计数仍可能偶发略低于 `ΔCNTPCT / Δ`（如 Round 6 与 Round 10）。
   - **异步相位量化效应**：采样循环 `start = counter()` 与定时器网格相位异步，单次 50 ms 窗口边界可出现 ±1 tick 的离散量化误差（例如冒烟测试中 `s1=51` 随后 `100, 150, ...`），属正常采样相位效应。
   - **尚未验证的边界**：本改进目前仅在单核（`-smp 1`）QEMU `virt` 平台的 `lab5`（0.5 s 窗口、无任务抢占负载）中完成定量实测；多核 SMP 每核独立 `CNTP_CVAL_EL0` 状态维护（需改为 per-CPU 数组）、高并发任务/串口中断混合负载（`lab10`）以及物理开发板 48 MHz 晶振上的对比效果尚未实测（已预约 OrangePi KunPeng Pro 开发板，计划在真机 Bonus 环节结合 `bench` 第 3 项补充验证）。

---

## 三、参考文献信息（供 `Overleaf报告模板/sections/07-references.tex`）

本阶段研发、架构核对与真机预备中实际查阅并直接依据的官方技术文档如下，可供写报告的组员按 GB/T 7714 格式并入参考文献：

1. **ARM Limited.** *Arm Architecture Reference Manual for A-profile architecture (ARM DDI 0487)*, Chapter D11: The Generic Timer (EL1 Physical Timer: `CNTFRQ_EL0`, `CNTPCT_EL0`, `CNTP_CTL_EL0`, `CNTP_TVAL_EL0`, `CNTP_CVAL_EL0` timer condition semantics). https://developer.arm.com/documentation/ddi0487/latest/
2. **ARM Limited.** *Arm Generic Interrupt Controller Architecture Specification, GIC architecture version 3 and version 4 (ARM IHI 0069)*, Non-secure EL1 Physical Timer PPI 30 & ICC/GICD/GICR system register interface. https://developer.arm.com/documentation/ihi0069/latest/
3. **QEMU Project.** *‘virt’ generic virtual platform (`virt`) — QEMU System Emulation Documentation*. https://www.qemu.org/docs/master/system/arm/virt.html
4. **ARM Limited.** *Arm Cortex-A Series Programmer's Guide for ARMv8-A (DEN0024A)*, Chapter 13: Memory Ordering & Barriers (`ISB` / `DSB` / `DMB`). https://developer.arm.com/documentation/den0024/a/
5. **深圳市迅龙软件有限公司.** *Orange Pi Kunpeng Pro 用户手册 (v0.4)*, 2025-04-14（第 1 章硬件规格、第 2.3 节启动拨码开关、第 2.9 节 Micro USB CH343P 调试串口、第 3.4 节 `GPIO4_19` 板载绿灯、第 4.4 节 TF 卡内核槽 `seek=32768` 烧录规范）.
6. **课程项目文档.** *miniEuler 真机上板指南（OrangePi KunPeng Pro / Ascend 310B Bonus）* 及 `03-qemu-labs/实验指导书.md`（重庆大学计算机学院 2026 年操作系统课程大作业）.
