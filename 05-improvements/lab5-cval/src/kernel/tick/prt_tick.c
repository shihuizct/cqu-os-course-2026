#include "os_attr_armv8_external.h"
#include "prt_typedef.h"
#include "prt_config.h"
#include "os_cpu_armv8_external.h"
#include "os_cpu_armv8.h"

extern U64 g_timerFrequency;
#ifdef OS_TIMER_USE_CVAL
extern U64 g_tickCycles;
extern U64 g_nextTickCval;
extern U64 g_tickCatchupSkips;
#endif

/* Tick计数 */
OS_SEC_BSS U64 g_uniTicks; //src/core/kernel/sys/prt_sys.c

extern U32 PRT_Printf(const char *format, ...);

/*
* 描述：Tick中断的处理函数。扫描任务超时链表、扫描超时软件定时器、扫描TSKMON等。
*/
OS_SEC_TEXT void OsTickDispatcher(void)
{
    // PRT_Printf("TickDispatcher\n");

    uintptr_t intSave;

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
    OsIntRestore(intSave);

    U32 cfgMask = 0x0;
    U64 cycle = g_timerFrequency / OS_TICK_PER_SECOND;
    // OS_EMBED_ASM("MSR CNTP_TVAL_EL0, %0" : : "r"(cycle) : "memory", "cc"); //设置中断周期

    OS_EMBED_ASM("MSR CNTP_CTL_EL0, %0" : : "r"(cfgMask) : "memory");
    PRT_ISB();
    OS_EMBED_ASM("MSR CNTP_TVAL_EL0, %0" : : "r"(cycle) : "memory", "cc");

    cfgMask = 0x1;
    OS_EMBED_ASM("MSR CNTP_CTL_EL0, %0" : : "r"(cfgMask) : "memory");
    PRT_ISB();
#endif

}

/*
* 描述：获取当前的tick计数
*/
OS_SEC_L2_TEXT U64 PRT_TickGetCount(void) //src/core/kernel/sys/prt_sys_time.c
{
    return g_uniTicks;
}