/* Me 21/12/2026: luong game chay o nhan 1, luong ve + SDL o nhan 0. */
#include <switch.h>
extern void host_log(const char* fmt, ...);
void cv_game_core(void)
{
    u32 a = svcGetCurrentProcessorNumber();
    Result r = svcSetThreadCoreMask(CUR_THREAD_HANDLE, 1, 1u << 1);
    svcSleepThread(1000000);
    host_log("switch: game thread core %u -> %u (rc 0x%x)\\n", a, svcGetCurrentProcessorNumber(), r);
}
