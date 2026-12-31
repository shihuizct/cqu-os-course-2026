# 实验报告截图（S00–S10）

> 生成日期：2026-12-30　方式：Windows Terminal 中真实执行图中命令后窗口截图（PrintWindow）
> 最终文件已同步复制到 `Overleaf报告模板/images/`，文件名与模板 `images/README.md` 要求一致。

| 文件 | 对应模板图位 | 内容 | 来源分图 |
|---|---|---|---|
| `S00.png` | S00 构建环境与 ELF 文件头 | 工具版本、lab1 手工构建、`readelf -h/-lW`（入口 `0x40200000`、LOAD 段、无 INTERP）、sha256 | `分图/S00a,b.png` |
| `S01.png` | S01 启动、栈顶和本组标记 | `check.py 1 2`、lab1 串口 28 字节含 `0d 0a`、符号表、GDB 断 `main`（PC/SP/out_str）、组号标记 `OS-G12` 与二进制字符串 | `分图/S01a,b.png` |
| `S02.png` | S02 四种格式与长度统计 | `check.py 2`、`formats: -7 42 2a OK`、511 个 `A`、长度边界 0~513 与补充格式 | `分图/S02.png` |
| `S04.png` | S04 两种调用号和异常现场 | `check.py 4`、两次 SVC（ESR=56000000, ELR=40200174/4020017c）、GDB 现场（x8=1、字符串指针） | `分图/S04.png` |
| `S05.png` | S05 5 与 5c 计时对照 | `check.py 5 5c` + 两组 10 行 sample（本轮 1000 Hz 实测 **878.00** ticks/s，500 Hz 实测 **456.00** ticks/s） | `分图/S05a,b.png` |
| `S06.png` | S06 6 与 6c 任务顺序 | `check.py 6 6c` + 两组事件计数（`1×10→2×10` 与 `2×10→1×10`，2 次 exit、1 次 IDLE） | `分图/S06.png` |
| `S07.png` | S07 7 与 7c 信号量和返回码 | `check.py 7 7c` + 两组 probe 错误码、P/V 顺序（初值 0/1 差异）、任务计数 | `分图/S07a,b.png` |
| `S08.png` | S08 MMU 寄存器和四组地址转换 | `check.py 8`、SCTLR/TTBR0/TCR/MAIR、4 组 AT 结果（`0x9001000` fault）、GDB 页表前两项 | `分图/S08.png` |
| `S10.png` | S10 Shell 交互、边界和满载恢复 | `check.py 10 10c`、`top`/`tick`/`topxxx`/退格/271/272/burst、13 个提示符、10c 满载 `RX error; dropped=29` 后 `top` 恢复、02 对照 `topxxx` 误匹配 | `分图/S10a,b,c.png` |

| `S11.png` | S11 本组改动前后对照（报告采用） | 采用仓库 05-improvements/lab5-cval 的 N=10 轮 ABAB 交替数据图（TVAL 875.60±11.65 / 452.60±6.04 ticks/s，CVAL 999.39±1.94 / 499.40±1.90 ticks/s）；原终端截图保存在 分图/S11.png | `05-improvements/lab5-cval/plot_s11.py` |

## 说明

- 每张图都是真实终端窗口（Windows Terminal + WSL Ubuntu-24.04）中执行图中命令的原始窗口截图，未对文字内容做后期修改；为适应一屏，较长的同一实验分成上下两块或多块（每块保留各自标签栏），再用 `截图脚本/merge.py` 去掉底部空白后纵向拼接成模板要求的单个 `Sxx.png`。
- 分图原始全尺寸文件保存在 `分图/`，便于单独取用。
- 图中少数长行用 `shortuart` 函数缩略为 `<271 chars>` 形式；这是执行时对超长串口行的显示省略，并未改动串口原始文件（原始文件在 `阶段7-中断Shell/out/lab10*/serial.uart`）。
- **S01 组号**：已使用实际组号 `OS-G12`（`lab1-group` 独立副本）重截；03 主源码仍为 `OS-L1`。
- **S05 数值**：截图对应的这一轮 `lab5/lab5c` 为 878.00 / 456.00 ticks/s，与 `阶段3-Tick计时/README.md` 记载的 853.74 / 448.00（另一轮）不同，属 QEMU 仿真计时随环境波动；写报告时请选用同一轮的数据（推荐直接采用截图这一轮并注明，或重跑一轮统一）。
- 生成脚本与中间文件在 `../截图脚本/`，如无需重截可整体删除（不影响实验源码与报告）。
