# 阶段 1　启动与输出（lab1、lab2）

> 完成日期：2026-12-30　执行：AI（WSL）　验收：本组同学

## 一、做了什么

1. **lab1**：构建并通过 `check.py 1`；检查 ELF 头与程序头、定位入口与栈顶符号；在 `asm.txt` 中追踪 `OsElxState → Start → OsEnterMain → main`；核对 `main` 里的 MMIO 写指令与循环次数；确认启动汇编中的 BSS 清零循环。
2. **lab2**：构建并通过 `check.py 2`；核实 `%d %u %x %s` 输出与 512 字节输入截断为 511 字节且 `rc=0`；追踪 `PRT_Printf → TryPrintf → vsnprintf_s → TryPutc → uart_poll_send`。
3. **附加实验 A（组号标记）**：在独立副本 `~/os-course/03-qemu-labs-ext/lab1-group` 中把 `OS-L1` 改为实际组号 `OS-G12`，手工重建并双重核对（串口 + `strings`），保留改动前后哈希。
4. **附加实验 B（lab2 边界）**：在独立副本中测试输入长度 0/1/509/510/511/512/513 的输出长度与返回值，并补充测试 `%c %X %o %b %%`。

> 说明：`check.py` 硬编码期望 `OS-L1`，因此组号实验只在独立副本里做，不改 `tools/check.py`。

## 二、执行步骤

```bash
cd ~/os-course/03-qemu-labs

# 1) 主实验（日志见 check_1_2.log，汇总见 results_1_2.txt）
python3 tools/check.py 1 2

# 2) 看静态证据
grep -E '__text_start|__os_sys_sp_end|__bss_start__|__bss_end__| out_str$|OsElxState|OsEnterMain| main$|EXITLOOP' out/lab1/elf.txt
od -An -tx1 out/lab1/serial.uart
grep -n -A12 '<main>:' out/lab1/asm.txt
grep -E 'TryPrintf|vsnprintf_s|uart_poll_send|PRT_Printf| main$' out/lab2/elf.txt

# 3) 断点（阶段 0 已跑过，见 阶段0/out/lab1/gdb.txt）
bash tools/debug.sh

# 4) 附加实验 A：组号标记（独立副本）
EXT=~/os-course/03-qemu-labs-ext
cp -r lab1 $EXT/lab1-group
sed -i 's/OS-L1/OS-G12/' $EXT/lab1-group/src/main.c
cmake -S $EXT/lab1-group/src -B $EXT/build1 && cmake --build $EXT/build1 --parallel 4
timeout 3 bash tools/qemu.sh $EXT/build1/miniEuler.elf
aarch64-linux-gnu-strings $EXT/build1/miniEuler.elf | grep Metal
sha256sum $EXT/build1/miniEuler.elf $EXT/build1/miniEuler.bin

# 5) 附加实验 B：lab2 长度边界（独立副本，main.c 换成本阶段写的测试程序）
cp -r lab2 $EXT/lab2-boundary
cp "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/阶段1-启动与输出/lab2_boundary_main.c" $EXT/lab2-boundary/src/main.c
cmake -S $EXT/lab2-boundary/src -B $EXT/build2 && cmake --build $EXT/build2 --parallel 4
timeout 3 bash tools/qemu.sh $EXT/build2/miniEuler.elf
```

## 三、结果

### lab1

- `results_1_2.txt`：`PASS lab1 serial checks`。
- 串口原始字节（`out/lab1/serial.uart`，28 字节）：

```text
41 41 72 63 68 36 34 20 … 5b 4f 53 2d 4c 31 5d 0d 0a
= "AArch64 Bare Metal [OS-L1]\r\n"
```

- ELF 头：`Class ELF64`，`Machine AArch64`，`Type EXEC`，入口 `0x40200000`，2 个程序头；唯一 LOAD 段 `VirtAddr=PhysAddr=0x40200000`，`MemSiz=0x20178`，无 `INTERP`（`out/lab1/elf.txt`）。
- 关键符号：`__text_start=0x40200000 = OsElxState`，`main=0x402000d8`，`out_str=0x40220148`（数组 29 字节，位于 `.data`，含结尾 NUL；实际发送 28 字节），`__os_sys_sp_end=0x40220140`，`EXITLOOP=0x40200110`。
- 启动路径（`asm.txt`）：
  - `OsElxState`（`0x40200000`）第一条指令 `mrs x6, currentel`，若为 EL1（`w6==4`）直接 `b.eq Start`；否则走 `OsEl2Entry`（配 `HCR_EL2/CPTR_EL2` 等）→ `OsEl2SwitchToEl1`（设 `ELR_EL2=Start`、`SPSR_EL2=0x3c5`、`eret`）。
  - `Start`（`0x40200090`）：`ldr x0,=__bss_start__; ldr x1,=__bss_end__; cmp; b.hs 2f; str xzr,[x0],#8; b 1b` 清 BSS；随后 `ldr x1,=__os_sys_sp_end; bic sp, x1, #0xf` 设栈；`b OsEnterMain`。
  - **本实验 `.bss` 为空**（`__bss_start__ = __bss_end__ = 0x40220178`，节大小 0），所以清零循环实际执行 0 次；它真正清零的是后续实验里才出现的 `NOBITS` 变量。
  - `main`：`adrp/add` 取 `out_str` 到 x1，`mov x2,#0x9000000`，循环 `ldrb w3,[x0,x1]; add x0,#1; str w3,[x2]; cmp x0,#0x1c; b.ne`，把 28 个字符逐个写 UART，循环结束 `ret` 回 `OsEnterMain` 后 `msr daif,x2` 屏蔽中断并落入 `EXITLOOP`（`b .`）。**注意 lab1 直接写 `0x09000000`，没有 `TXFF` 状态轮询**（轮询从 lab2 的 `uart_poll_send` 开始）。
- GDB（阶段 0 留存）：断 `main` 时 `pc=0x402000d8`，`sp=0x40220140`（低 4 位为 0，等于 `__os_sys_sp_end`），`out_str` 在 `0x40220148`。

### lab2

- `results_1_2.txt`：`PASS lab2 serial checks`。
- 串口（`out/lab2/serial.uart`）含 `Test PRT_Printf int format 10`、`formats: -7 42 2a OK`；`BEGIN>` 与 `<END rc=0` 之间恰为 511 个 `A`（输入 512 个 `A`，缓冲区 `OS_MAX_SHOW_LEN=0x200=512`，留 1 字节给 NUL）。
- 函数符号：`PRT_Printf=0x402002d4` → `TryPrintf=0x40200258`（栈上 `char buff[512]`，`vsnprintf_s(buff,512,512,...)`，输出到 `TryPutc`）→ `vsnprintf_s=0x402005d0`；`uart_poll_send=0x40200208` 先读 `FR(0x09000018)` 的 `TXFF(bit5)` 再写 `DR`，`TryPutc` 在 `\n` 后补发 `\r`（所以串口里换行呈 `\n\r`）。
- 附加实验 A（组号）：
  - 改动：`char out_str[] = "AArch64 Bare Metal [OS-G12]\r\n";`
  - 串口输出：`AArch64 Bare Metal [OS-G12]`；`strings` 同样命中。
  - 哈希（见 `group_banner_SHA256SUMS.txt`）：原版 ELF `2746e45c…6ee4` → 改后 ELF `7ba3106b…2f5b`；原版 BIN `40d91b96…83b5` → 改后 BIN `c05901c0…2543`。说明改字符串只动 `.data` 内容，但 ELF/BIN 整体哈希都会变化（大小不变）。
- 附加实验 B（长度边界，`lab2_boundary_summary.txt`）：

| 输入长度 | 实际输出 A 个数 | rc |
|---:|---:|---:|
| 0 | 0 | 0 |
| 1 | 1 | 0 |
| 509 | 509 | 0 |
| 510 | 510 | 0 |
| 511 | 511 | 0 |
| 512 | **511** | 0 |
| 513 | **511** | 0 |

  `PRT_Printf` 对超过 511 字节的输入静默截断且始终返回 0（`OS_OK`），不会告知调用者发生了截断。
  补充格式输出：`formats2: Z 2A 10 101 %`（`%c→Z`、`%X→2A`、`%o` 8→`10`、`%b` 5→`101`、`%%→%`），说明 `vsnprintf_s.c` 实际支持的格式比 lab2 主测试多。

- 实验过程中的一次真实故障：附加实验 B 第一版在 `main` 里定义了局部 `const int lens[]` 数组，配合 `-nostdlib` 链接时报
  `undefined reference to 'memcpy'`（GCC 把它优化成 `memcpy` 调用）。把数组移到文件作用域并给测试缓冲区加 `volatile` 后解决。这说明 `-ffreestanding -nostdlib` 下编译器仍可能生成库函数调用，与指导书第 5 节“移植问题 · lab6 起 `memset` 未定义”是同一类问题。

## 四、你该如何验收

在 WSL 中：

```bash
cd ~/os-course/03-qemu-labs

# 验收 1：单独重跑 lab1、lab2
python3 tools/check.py 1 2          # 期望两行 PASS

# 验收 2：lab1 串口必须逐字节是 28 字节
od -An -tx1 out/lab1/serial.uart    # 期望 41 41 72 63 ... 5d 0d 0a

# 验收 3：ELF 入口、无 INTERP
aarch64-linux-gnu-readelf -h -lW out/lab1/miniEuler.elf | grep -E 'Entry|LOAD|INTERP'

# 验收 4：lab2 输出中间恰好 511 个 A
python3 - <<'PY'
s = open('out/lab2/serial.uart','rb').read().split(b'BEGIN>')[1].split(b'<END')[0]
print(len(s), set(s))
PY
# 期望输出：511 {65}

# 验收 5：附加实验结论（直接打开本目录下的文件即可）
cat "/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/阶段1-启动与输出/lab2_boundary_summary.txt"
```

对应证据文件（本目录）：

| 文件 | 内容 |
|---|---|
| `results_1_2.txt` / `check_1_2.log` | 两个用例的 PASS 汇总与完整输出 |
| `out/lab1/` | `serial.uart`、`elf.txt`、`asm.txt`、`miniEuler.map`、`SHA256SUMS`、`qemu.txt` |
| `out/lab2/` | 同上 + `build.txt` |
| `group_banner_serial.uart`、`group_banner_strings.txt`、`group_banner_SHA256SUMS.txt` | 组号实验的输出、字符串与哈希 |
| `out/lab2_boundary_serial.uart`、`lab2_boundary_summary.txt` | 长度边界实验原始串口与解析结果 |

> 本组为第 12 组，组号标记使用 `OS-G12`（在独立副本 `lab1-group` 中修改并重建）；03 主源码保留 `OS-L1` 以匹配 `tools/check.py` 默认期望。
