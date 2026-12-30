"""va_nhip_cv.py: them bo tinh nhip vao lsfg_cv.c (sua ngay trong tools\\lsfg\\ports\\cv) + CMake cua va_lsfg_cv.py. Chay 1 lan, 24/12/2026."""
import os, shutil
H = os.path.dirname(os.path.abspath(__file__))
def va(p, cap, dau):
    p = os.path.join(H, p); s = open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    if dau in s: print('da va', p); return
    for a, b in cap:
        assert s.count(a) == 1, (p, s.count(a), a[:70]); s = s.replace(a, b)
    shutil.copy(p, p + '.bak-20261224a'); open(p, 'w', encoding='utf-8', newline='').write(s); print('OK', p)
va('lsfg_cv.c', [
 ('static FILE* lg;\n', '''#include <switch.h>
/* moc nop anh cho bo tinh nhip (lsfg_switch/src/nhip.cpp) */
Result __real_nwindowQueueBuffer(NWindow* a, s32 b, const NvMultiFence* c);
Result __wrap_nwindowQueueBuffer(NWindow* a, s32 b, const NvMultiFence* c)
{
    Result r = __real_nwindowQueueBuffer(a, b, c);
    if (R_SUCCEEDED(r)) lsw_nhip_nop(c);
    return r;
}
static FILE* lg;
'''),
 ('    if (g) say("LSFG BAT', '    if (g) say("bo tinh nhip: %d", lsw_nhip_bat());\n    if (g) say("LSFG BAT'),
 ('        save(); lsw_gl_run(g); restore();\n', '        lsw_nhip_tinh(&p);\n        save(); lsw_gl_timestamps(g, p.timestamps, p.count); lsw_gl_run(g); restore();\n'),
 ('    p_bindfb(GL_FRAMEBUFFER, 0);\n    report();\n    return r;\n', '    p_bindfb(GL_FRAMEBUFFER, 0);\n    lsw_nhip_nhan(r, 0);\n    report();\n    return r;\n'),
 ('    p_bindfb(GL_FRAMEBUFFER, 0);\n    return 1;\n', '    p_bindfb(GL_FRAMEBUFFER, 0);\n    lsw_nhip_nhan(0, 0);\n    return 1;\n'),
 ('    n_real = n_gen = n_skip = n_show = 0; t0 = t;\n', '    { char b[400] = ""; lsw_nhip_bao(b, sizeof b); say("   %s", b); }\n    n_real = n_gen = n_skip = n_show = 0; t0 = t;\n'),
], 'lsw_nhip')
va('va_lsfg_cv.py', [
 ("K=os.path.expanduser('~/sh4_lsfg/src/src/switch/')", "K=os.path.expanduser('~/sho_nx/proj/nx/')"),
 ('target_link_libraries(recvx PRIVATE cvlsfg EGL glapi drm_nouveau)', 'target_link_libraries(recvx PRIVATE cvlsfg EGL glapi drm_nouveau)\n    target_link_options(recvx PRIVATE -Wl,--wrap=nwindowQueueBuffer)'),
], '--wrap=nwindowQueueBuffer')
p = os.path.join(H, '..', '..', 'lsfg_switch', 'src', 'nhip.cpp'); s = open(p, encoding='utf-8', newline='').read()
if 'kind == 2' not in s:
    for a, b in [
     ('  last_v = v;\n  if (kind == 1) {', '  last_v = v;\n  if (kind == 2) return;  // anh lap lai / khong nhan: chi chiem cho tren man\n  if (kind == 1) {'),
     ('  uint8_t l = 0x80;\n', '  uint8_t l = 0;\n'),
     ('a.kind = l != 0x80; a.idx = a.kind ? uint8_t(l - 1) : 0;', 'a.kind = l == 0 ? 2 : l == 0x80 ? 0 : 1; a.idx = a.kind == 1 ? uint8_t(l - 1) : 0;'),
    ]:
        a2 = a.replace('\n', '\r\n') if '\r\n' in s else a; b2 = b.replace('\n', '\r\n') if '\r\n' in s else b
        assert s.count(a2) == 1, a; s = s.replace(a2, b2)
    open(p, 'w', encoding='utf-8', newline='').write(s); print('OK nhip.cpp')
