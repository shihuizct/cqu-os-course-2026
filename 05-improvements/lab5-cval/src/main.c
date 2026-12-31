#include "prt_typedef.h"
#include "prt_tick.h"
#include "cpu_config.h"
#include "prt_gic_external.h"

extern U32 PRT_Printf(const char *format, ...);
extern U32 PRT_UartInit(void);
extern void CoreTimerInit(void);
extern U32 OsHwiInit(void);

#include "prt_config.h"
extern U64 g_timerFrequency;
static U64 counter(void)
{
    U64 v;
    asm volatile("isb; mrs %0, cntpct_el0" : "=r"(v) :: "memory");
    return v;
}

S32 main(void)
{
    // 初始化GIC
    OsGicConfigRegister((uintptr_t)OS_GIC_BASE_ADDR, (uintptr_t)OS_GICR_OFFSET, (uintptr_t)OS_GICR_STRIDE);
    OsHwiInit();

    // OsGicClearInt(TEST_CLK_INT); // 清除中断
    OsGicEnableInt(TEST_CLK_INT);


    // 启用Timer
    CoreTimerInit();

    PRT_UartInit();

    PRT_Printf("            _       _ _____      _             _             _   _ _   _ _   _           \n");
    PRT_Printf("  _ __ ___ (_)_ __ (_) ____|   _| | ___ _ __  | |__  _   _  | | | | \\ | | | | | ___ _ __ \n");
    PRT_Printf(" | '_ ` _ \\| | '_ \\| |  _|| | | | |/ _ \\ '__| | '_ \\| | | | | |_| |  \\| | | | |/ _ \\ '__|\n");
    PRT_Printf(" | | | | | | | | | | | |__| |_| | |  __/ |    | |_) | |_| | |  _  | |\\  | |_| |  __/ |   \n");
    PRT_Printf(" |_| |_| |_|_|_| |_|_|_____\\__,_|_|\\___|_|    |_.__/ \\__, | |_| |_|_| \\_|\\___/ \\___|_|   \n");
    PRT_Printf("                                                     |___/                               \n");

    // PRT_Printf("ctr-a h: print help of qemu emulator. ctr-a x: quit emulator.\n\n");

    PRT_Printf("rate=%u freq=%lu\n", (unsigned)OS_TICK_PER_SECOND,
               (unsigned long)g_timerFrequency);
    U64 start = counter();
    U64 first = PRT_TickGetCount();
    for (unsigned i = 1; i <= 10; ++i) {
        while (counter() - start < i * g_timerFrequency / 20) {}
        U64 elapsed = counter() - start;
        U64 ticks = PRT_TickGetCount() - first;
        PRT_Printf("sample=%u cycles=%lu ticks=%lu\n", i,
                   (unsigned long)elapsed, (unsigned long)ticks);
    }
    for (;;) asm volatile("wfi");
}
